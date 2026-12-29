# SuperPath Backend

Django REST Framework API for SuperPath accounts, statements, document imports, and authorization.

[Architecture and data flow](docs/architecture.md) · [API examples](docs/api-examples.md) · [Sample PDFs](samples/README.md)

## Stack

- Python
- Django REST Framework
- PostgreSQL
- Redis (session check cache)
- JWT authentication
- Guardian object permissions
- UUID public identifiers

## Project Structure

```text
src/
├── sucore/
│   ├── settings/
│   │   ├── configs/
│   │   │   └── base.py
│   │   └── environments/
│   │       ├── development.py
│   │       ├── test.py
│   │       └── production.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
├── su_auth/            # registration, sessions, sign-in limits, cleanup
├── su_accounts/        # accounts, confirmed statements, transactions
├── su_statements/      # statement imports up to confirmation, and their monitoring
└── su_projections/     # retirement calculator; stores nothing
```

Every `su_*` app has the same folders. One that is not needed yet is an empty package.

| Folder | Holds |
|---|---|
| `constants/` | Fixed values, choices, limits and permission names. Never imports models |
| `entities/` | Dataclasses and typed dictionaries passed between layers |
| `managers/` | Querysets with reusable filters, attached to the models |
| `models/` | One file per model |
| `repositories/` | Database reads, writes and row locks, built on the managers |
| `validations/` | Checks that accept or refuse input |
| `services/` | Business rules and transactions. Calls repositories, not `Model.objects` |
| `serializers/`, `views/` | API input, output and endpoints. Views check permissions |
| `management/commands/`, `migrations/`, `tests/` | As usual in Django |

Only `models/__init__.py` re-exports names; import everything else from its own module. `su_statements/services/pdf_text.py` also runs as a separate process without Django, so the `__init__.py` files above it must stay empty.

Good places to start:

- `su_statements/services/workflow.py`: import states and audit; `imports.py` has the member's actions, `worker.py` the worker's steps
- `su_statements/services/parser.py`: text to extracted and normalised values
- `su_statements/validations/statement.py`: what blocks or warns at confirmation
- `su_projections/services/calculator.py`: the formula, with no Django or database access
- `su_projections/constants/rules.py`: superannuation rates and caps, reviewed every 1 July

`sucore` owns project configuration and shared infrastructure. `su_accounts` owns account and transaction domain behavior. `su_statements` owns imports and writes to the account only when a member confirms one. Run Django commands through `src/manage.py`.

## Local Development

```bash
uv sync
cp .env.example .env
docker compose up -d
uv run python src/manage.py migrate
uv run python src/manage.py runserver
```

Create a member in the web app, or with `POST /api/v1/auth/register/`. For ready-made synthetic users, set `DEMO_PASSWORD` in `.env` to a password of your choice, then run:

```bash
uv run python src/manage.py seed_demo      # sarah-synthetic, a member with transactions
uv run python src/manage.py seed_admins    # admin-synthetic and support-synthetic
```

Uploads stay queued until the import worker runs. Start it in a second terminal:

```bash
uv run python src/manage.py process_imports
```

PostgreSQL is required. Django and Docker Compose both read `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` from `.env`; Django also reads `POSTGRES_HOST` and `POSTGRES_PORT`. The example credentials are for local development only. CI reads its database credentials from the `CI_POSTGRES_DB`, `CI_POSTGRES_USER`, and `CI_POSTGRES_PASSWORD` GitHub Actions secrets.

To reset a member's forgotten password, sign in to the Django admin site (`/admin/`) as a superuser, open the user and choose **Reset password**. Create a superuser with `uv run python src/manage.py createsuperuser`. The import administrator roles cannot reset passwords.

Both seed commands refuse to run without `DEMO_PASSWORD`, with a weak one, or when `DEBUG` is off. There is no default password.

`manage.py` uses the development settings. `wsgi.py` and `asgi.py` use the production ones unless `DJANGO_SETTINGS_MODULE` says otherwise. On a server, set `DJANGO_SETTINGS_MODULE=sucore.settings.environments.production` for `manage.py` too, including the import worker. Production settings read:

| Variable | Default | Purpose |
|---|---|---|
| `SECURE_SSL_REDIRECT` | `true` | Redirect HTTP to HTTPS |
| `SECURE_HSTS_SECONDS` | `3600` | How long browsers insist on HTTPS; raise it once HTTPS works |
| `TRUST_PROXY_SSL_HEADER` | `false` | Trust `X-Forwarded-Proto`. Needed behind a proxy that ends HTTPS, and safe only if that proxy always sets or removes the header |

The `Dockerfile` builds one image for the API (Gunicorn) and the worker (`python src/manage.py process_imports`), with the production settings as the default. Set `WEB_CONCURRENCY` for the number of API processes. Both containers need the same volume at `/data/statements`. Logs go to stderr.

The baseline health endpoint is `GET /api/v1/health/`.

## Statement Imports

```text
queued -> processing -> review_required -> confirmed
              |
              v
           failed -> queued (retry)
```

Any import that is not confirmed can be discarded.

| Endpoint under `/api/v1/member/imports/` | Purpose |
|---|---|
| `GET` | List the member's imports, without discarded ones |
| `POST` (multipart, `file`) | Upload a PDF; returns the queued import |
| `GET {uuid}/` | Status, extracted, normalised and reviewed values, issues, history |
| `PUT {uuid}/review/` | Save corrections: `{"revision", "values"}` |
| `POST {uuid}/confirm/` | Confirm: `{"revision", "acknowledged_warnings"}` |
| `POST {uuid}/retry/` | Queue a failed import again |
| `POST {uuid}/discard/` | Give up; deletes the PDF, keeps the history |

- `uuid` is random and says nothing about the primary key. Money is integer cents, signed by its effect on the balance, so fees and insurance premiums are normally negative.
- Four representations are kept apart: `raw_text`, `extracted_values` (as printed, with confidence and warnings), `normalised_values`, and the confirmed `Statement` row. `reviewed_values` is the member's working copy. Extraction is written once.
- Each issue has a `severity`. An `error` blocks confirmation. A `warning` must be acknowledged by its `key`. `revision` ties both to the values the member saw; an outdated one returns `409`.
- Confirmation is one transaction. It adds the transactions, and replaces the account's fund, balances and period only if the statement is newer or the account is still empty. A period the account already has data for is refused.
- Access follows the member's account: reading needs `view_memberaccount`, everything else `change_memberaccount`.
- PDFs are stored under `STATEMENT_STORAGE_DIR` (default `media/statements`), are never served, and must be reachable by both the API and the worker. Limits (5 MB, 40 pages, 30 seconds) are in the settings.
- `process_imports` uses PostgreSQL as its queue, so several can run at once. An import held for over 5 minutes is marked failed and can be retried.

The parser reads text PDFs with one labelled value per line and one transaction per line, like those in `samples/`. It does not read scans. `synthetic-statement-2025-h2.pdf` follows on from the `seed_demo` member and has no issues; `synthetic-statement-2026-h1-unclear.pdf` follows on from that and needs corrections. The other samples fail on purpose. See [samples/README.md](samples/README.md).

## Import Monitoring

Read-only endpoints under `/api/v1/admin/`, for administrators who diagnose imports.

| Endpoint | Purpose | Permission |
|---|---|---|
| `GET imports/overview/` | Imports per status, failure reasons, and whether the worker is behind | `monitor_imports` |
| `GET imports/?view=&cursor=` | Imports, newest first. `view` is `all`, `failed`, `incomplete`, `confirmed` or `discarded` | `monitor_imports` |
| `GET imports/{uuid}/` | One import: attempts, failure, how well it was read, open issues, history | `monitor_imports`; the history also needs `view_import_audit` and is otherwise `null` |
| `GET audit-events/?cursor=` | History of every import | `view_import_audit` |

- Both lists use the cursor paging described in [docs/api-examples.md](docs/api-examples.md#transactions).
- Migrations create two roles, as Django groups: **Import support** (`monitor_imports`) and **Import administrator** (both). Assign them in the Django admin site.
- Responses never contain names, file names, statement text or amounts. A member is only an opaque `member_reference`.
- A role gives no access to member endpoints, and administrators cannot retry or discard a member's import.
- `GET /api/v1/me/` tells the web app which pages to offer. It is not a security check.
- `uv run python src/manage.py seed_admins` creates `admin-synthetic` and `support-synthetic` with `DEMO_PASSWORD`. It runs only when `DEBUG` is on, and leaves member data alone.

## Retirement Projections

Estimates for a demonstration with synthetic data, not financial advice.

| Endpoint | Purpose |
|---|---|
| `GET /api/v1/member/projections/starting-point/` | Suggested balance and yearly costs from the member's account, and the rates in use |
| `POST /api/v1/member/projections/compare/` | Calculate and compare 1 to 3 scenarios; nothing is saved |

```json
{
  "member": {
    "current_age": 40,
    "current_balance_cents": 12875000,
    "annual_salary_cents": 10000000,
    "annual_costs_cents": 122003,
    "salary_growth_percent": "3.00",
    "inflation_percent": "2.50"
  },
  "scenarios": [
    {
      "name": "Current plan",
      "retirement_age": 67,
      "employer_rate_percent": "12.00",
      "salary_sacrifice_cents": 0,
      "investment_return_percent": "6.00"
    }
  ]
}
```

- Each scenario returns its final balance, the same in today's dollars, the difference from the first scenario, totals, warnings, and every year. Tax and costs are negative, so each year's opening balance plus its amounts equals its closing balance.
- The formula and its rounding are described at the top of `services/calculator.py`. The investment return is meant to be after investment fees and tax on earnings.
- Not included: the Age Pension, after-tax contributions, tax on contributions above the concessional cap, Division 293 tax, and changes to the rules. Going over the cap in the first year, or retiring before preservation age, returns a warning.
- `constants/rules.py` holds the 2026-27 rates. Update it every 1 July.
- Access needs `view_memberaccount` on the member's account.

## API Schema

[docs/openapi.yaml](docs/openapi.yaml) is the contract the web app's types are generated from. A test fails when it is out of date. After changing a view or serializer, update it and then run `pnpm generate:api` in `super-path-fe`:

```bash
uv run python src/manage.py spectacular --validate --fail-on-warn --file docs/openapi.yaml
```

Views state what they accept and return with `extend_schema`.

## Validation

```bash
uv run python src/manage.py migrate --check
uv run python src/manage.py makemigrations --check --dry-run
uv run python src/manage.py check
uv run mypy
uv run python src/manage.py test su_accounts su_statements su_projections sucore.tests sucore.test_urls
```

## Security Conventions

- JWT access and refresh authentication
- Short-lived access tokens and revocable refresh state
- `POST /api/v1/auth/register/` is open to everyone: it creates a member with an empty account and signs them in. No email address is asked for. Usernames are unique whatever their case, and passwords must pass Django's validators
- `POST /api/v1/auth/login/` and `register/` return only the access token; the refresh token is set as an `HttpOnly`, `SameSite=Strict` cookie scoped to `/api/v1/auth/`
- `POST /api/v1/auth/refresh/` rotates the cookie; `POST /api/v1/auth/logout/` revokes and clears it. Both require an `Origin` listed in `CORS_ALLOWED_ORIGINS`
- Each sign-in is an `AuthSession` whose ID is in both tokens. Logout revokes it, which stops its access tokens immediately
- Session checks are cached in Redis (`REDIS_URL`) for 60 seconds, and logout updates the cache at once. If Redis is down, checks go to PostgreSQL; if it fails during a logout, a cached session can stay valid for up to 60 seconds
- Reusing an already rotated refresh token more than 10 seconds later revokes the session
- 10 failed sign-ins for a username within 15 minutes return `429` with `Retry-After`. The limit is per username because the web app's server makes every request, so all members share its IP address
- Members need the `view_memberaccount` object permission on their account, and `change_memberaccount` to import statements. Both are granted when the account is created
- Schedule `uv run python src/manage.py flush_auth_state` daily to delete expired tokens, sessions, and sign-in attempts
- The cookie is `Secure` except under development settings, so deployments need HTTPS and a web app on the same site as the API
- Random UUIDs for public API identifiers
- ACL-style roles and object permissions

## Boundary

Database primary keys remain internal. API routes and responses identify records by random UUID. Every endpoint requires sign-in, except health and the ones under `auth/`. Views check permissions with `permission_classes`, using the classes in each app's `permissions.py`; services expect that to have happened. Member services are given the member's account and only look inside it.
