---
name: run-super-path
description: Run, start, build, test, screenshot and drive SuperPath, the Django API (super-path-be) and Next.js web app (super-path-fe) together. Use when asked to launch the app, log in, take a screenshot of the dashboard, check a UI or API change in the real app, call backend services directly, or run the test, typecheck and lint suites.
---

SuperPath is a Django REST API plus a Next.js member dashboard, backed by
Postgres. `stack.sh` starts both on spare ports with a throwaway database;
`driver.mjs` drives the web app in headless Chromium from commands on stdin.

All paths are relative to the `super-path/` root, the folder that holds
`super-path-be/` and `super-path-fe/`.

## Prerequisites

Docker (running), `uv`, Node 24+, `pnpm`, `curl`, `lsof`. Verified on macOS arm64 only.
On Linux, Chromium also needs system libraries; Playwright's
`install --with-deps` is the usual route, not tested here.

## Setup (once per checkout)

```bash
[ -f super-path-be/.env ] || cp super-path-be/.env.example super-path-be/.env
(cd super-path-be && uv sync --locked)
(cd super-path-fe && pnpm install --frozen-lockfile)
(cd .claude/skills/run-super-path && npm install && PLAYWRIGHT_SKIP_BROWSER_GC=1 npx playwright-core install chromium-headless-shell)
```

Postgres, if it is not already running:

```bash
(cd super-path-be && docker compose up -d postgres)
```

## Run (agent path)

```bash
.claude/skills/run-super-path/stack.sh up      # migrates, seeds, waits until both servers answer
.claude/skills/run-super-path/driver.mjs <<'EOF'
login
ss dashboard
filter Fees
rows
lang "Tiếng Việt"
viewport 390 844
ss mobile-vi
problems
EOF
.claude/skills/run-super-path/stack.sh down    # stops both and drops the agent database
```

- Web: http://localhost:3100. API: http://localhost:8100/api/v1. Override with `WEB_PORT` / `API_PORT`.
- Screenshots: `.claude/skills/run-super-path/.run/shots/<name>.png`. Open them and look.
- Logs: `api.log`, `worker.log` and `web.log` in `.claude/skills/run-super-path/.run/`.
- The import worker does not reload on edits. After changing `su_statements`, run `down` and `up`.
- Both servers reload on source edits. After adding a migration, run `stack.sh manage migrate`.

The driver exits 1 at the first failed command and saves `failure.png`.
Browser errors and failed requests are printed at the end of every run.

| command | what it does |
|---|---|
| `login [user] [password]` | Sign in (defaults to the seeded member) and wait for the table |
| `nav [path]` | Open a path without signing in |
| `filter <label>` / `lang <label>` | Pick from the category filter / language select |
| `select <trigger> <label>` | Same, for any other `Select` |
| `rows` | Print the transaction table, one row per line |
| `fill <sel> <value>`, `click <sel>`, `press <key>`, `wait <sel>` | Playwright actions; quote arguments with spaces |
| `upload <sel> <file>` | Choose a file; sample PDFs are in `super-path-be/samples/` |
| `text [sel]`, `eval <js>`, `problems` | Read text, evaluate JS, list browser errors so far |
| `viewport <w> <h>`, `ss [name]` | Resize, full-page screenshot |

### API only

```bash
B=http://localhost:8100/api/v1
T=$(curl -s $B/auth/login/ -H 'Content-Type: application/json' \
  -d "{\"username\":\"sarah-synthetic\",\"password\":\"$(cat .claude/skills/run-super-path/.run/demo-password)\"}" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["access"])')
curl -s $B/member/account/ -H "Authorization: Bearer $T"
curl -s "$B/member/transactions/?category=fee" -H "Authorization: Bearer $T"
```

### Direct invocation (backend internals)

`stack.sh manage` is `manage.py` against the agent database; needs `stack.sh up` first.

```bash
.claude/skills/run-super-path/stack.sh manage shell -v 0 -c "
from django.contrib.auth import get_user_model
from su_accounts.repositories.accounts import find_by_user
from su_accounts.services.accounts import get_account_totals
print(get_account_totals(find_by_user(get_user_model().objects.get(username='sarah-synthetic'))))"
```

## Test

```bash
.claude/skills/run-super-path/stack.sh manage test su_accounts su_statements su_projections sucore.tests sucore.test_urls
(cd super-path-fe && pnpm typecheck && pnpm lint && pnpm test && pnpm build)
```

Frontend tests render the review and calculator forms only; use the driver for other UI behaviour.

## Gotchas

- **Do not use ports 8000/3003 or the `superpath` database.** They belong to the
  developer's own session, and `seed_demo` deletes and recreates the demo member's transactions.
- **Next.js allows one `next dev` per project.** If the developer's is running, `stack.sh up`
  cannot start another. Use `PROD=1 stack.sh up`, which serves a production build next to it
  (rerun it after source edits), or drive theirs: `WEB_URL=http://localhost:3003 driver.mjs`.
- **Most API failures do not show in the browser.** The Next.js server loads pages and makes
  changes, so look in `web.log`, then `api.log`. Only rows loaded by scrolling a table come
  straight from the API.
- **The round badge at the bottom left of screenshots** is the `next dev` indicator, not the app.
- **Selects are Base UI popups, not `<select>`.** `fill` and native select calls do
  not work on them; use `filter`, `lang` or `select`.
- **Every driver run is a new browser.** Put `login` in each script. Labels follow
  the language, so after `lang "Tiếng Việt"` use Vietnamese labels in `filter`.
- **The seeded users' password is random.** `stack.sh up` writes it to `.run/demo-password`, and
  `login` reads it. For another server, set `DEMO_PASSWORD`, or register a member at `/register`.
- **To test a failed sign-in, do not use `login`** (it waits for the table and times
  out). Use `nav`, `fill #username x`, `fill #password y`,
  `click button[type=submit]`, `text [role=alert]`.
- **`The "…" variable is not set` from `docker compose` is harmless.** Compose reads the
  `$` in a `.env` secret as a variable. Only `POSTGRES_*` values matter to it.
- **Identifiers in API responses are `uuid` fields.**

## Troubleshooting

- **`port 8100 is taken by another process`**: check the owner with
  `lsof -i tcp:8100`, or choose another with `API_PORT=8101 stack.sh up`.
  The driver picks up a changed `WEB_PORT` by itself.
- **`net::ERR_CONNECTION_REFUSED` from the driver**: the stack is down. Run
  `stack.sh status`, then `stack.sh up`.
