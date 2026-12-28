# SuperPath Backend

Django REST Framework API for SuperPath accounts, statements, document imports, and authorization.

## Stack

- Python
- Django REST Framework
- PostgreSQL
- Redis (session check cache)
- JWT authentication
- Guardian object permissions
- Hashids public identifiers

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
├── su_auth/            # sessions, sign-in limits, cleanup
└── su_accounts/
    ├── migrations/
    ├── management/
    ├── models.py
    ├── serializers.py
    ├── views.py
    └── urls.py
```

`sucore` owns project configuration and shared infrastructure. `su_accounts` owns account and transaction domain behavior. Run Django commands through `src/manage.py`.

## Local Development

```bash
uv sync
cp .env.example .env
docker compose up -d
uv run python src/manage.py migrate
uv run python src/manage.py seed_demo
uv run python src/manage.py runserver
```

PostgreSQL is required. Django and Docker Compose both read `POSTGRES_DB`, `POSTGRES_USER`, and `POSTGRES_PASSWORD` from `.env`; Django also reads `POSTGRES_HOST` and `POSTGRES_PORT`. The example credentials are for local development only. CI reads its database credentials from the `CI_POSTGRES_DB`, `CI_POSTGRES_USER`, and `CI_POSTGRES_PASSWORD` GitHub Actions secrets.

The baseline health endpoint is `GET /api/v1/health/`.

## Validation

```bash
uv run python src/manage.py migrate --check
uv run python src/manage.py check
uv run mypy
uv run python src/manage.py test su_accounts sucore.tests sucore.test_urls
```

## Security Conventions

- JWT access and refresh authentication
- Short-lived access tokens and revocable refresh state
- `POST /api/v1/auth/token/` returns only the access token; the refresh token is set as an `HttpOnly`, `SameSite=Strict` cookie scoped to `/api/v1/auth/`
- `POST /api/v1/auth/token/refresh/` rotates the cookie; `POST /api/v1/auth/logout/` revokes and clears it. Both require an `Origin` listed in `CORS_ALLOWED_ORIGINS`
- Each sign-in is an `AuthSession` whose ID is in both tokens. Logout revokes it, which stops its access tokens immediately
- Session checks are cached in Redis (`REDIS_URL`) for 60 seconds, and logout updates the cache at once. If Redis is down, checks go to PostgreSQL; if it fails during a logout, a cached session can stay valid for up to 60 seconds
- Reusing an already rotated refresh token more than 10 seconds later revokes the session
- 10 failed sign-ins for a username within 15 minutes return `429` with `Retry-After`. The limit is per username because the web app's server makes every request, so all members share its IP address
- Members need the `view_memberaccount` object permission on their account. It is granted when the account is created
- Schedule `uv run python src/manage.py flush_auth_state` daily to delete expired tokens, sessions, and sign-in attempts
- The cookie is `Secure` except under development settings, so deployments need HTTPS and a web app on the same site as the API
- Hashids for public API resource identifiers
- ACL-style roles and object permissions

## Boundary

Database primary keys remain internal. API routes and response identifiers expose Hashids. Authentication and permission checks must occur at endpoint and service boundaries.
