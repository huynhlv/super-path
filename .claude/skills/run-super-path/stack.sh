#!/usr/bin/env bash
# Isolated SuperPath stack for agents: own ports, own database, so it can run
# next to a developer's servers on :8000/:3003 without touching their data.
#   stack.sh up      create DB, migrate, seed, start API + import worker + web, wait until ready
#   stack.sh down    stop them all and drop the agent database
#   PROD=1 stack.sh up   build and serve the production web app; works next to a running `next dev`
#   stack.sh status  show what is running
#   stack.sh manage  run manage.py against the agent database
set -euo pipefail

SKILL="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$SKILL/../../.." && pwd)"
BE="$ROOT/super-path-be"
WEB="$ROOT/super-path-fe/apps/web"
RUN="$SKILL/.run"
API_PORT="${API_PORT:-8100}"
WEB_PORT="${WEB_PORT:-3100}"
DB="${AGENT_DB:-superpath_agent}"
PY="$BE/.venv/bin/python"
API_URL="http://localhost:$API_PORT/api/v1"
WEB_URL="http://localhost:$WEB_PORT"
mkdir -p "$RUN"
# The browser calls the API too. Next.js fixes this address at build time.
export NEXT_PUBLIC_API_BASE_URL="$API_URL"

[[ "$DB" == *agent* ]] || { echo "AGENT_DB must contain 'agent' (down drops it)"; exit 1; }

# Real environment variables win over super-path-be/.env.
export STATEMENT_STORAGE_DIR="$RUN/statements"
# A random password for the seeded users, made by `up`.
[[ -f "$RUN/demo-password" ]] && export DEMO_PASSWORD="$(cat "$RUN/demo-password")"
manage() { (cd "$BE" && POSTGRES_DB="$DB" "$PY" src/manage.py "$@"); }

# Run one SQL statement from the server's maintenance database.
admin_sql() {
  (cd "$BE" && POSTGRES_DB=postgres SQL="$1" "$PY" src/manage.py shell -v 0 -c '
import os
from django.db import connection
with connection.cursor() as c:
    c.execute(os.environ["SQL"])
    print(c.fetchone() if c.description else "ok")')
}

listening() { lsof -ti "tcp:$1" -sTCP:LISTEN >/dev/null 2>&1; }

alive() { [[ -f "$RUN/$1.pid" ]] && kill -0 "$(cat "$RUN/$1.pid")" 2>/dev/null; }

wait_url() { # name url
  for _ in $(seq 1 60); do
    curl -sf -o /dev/null "$2" && return 0
    alive "$1" || break
    sleep 0.5
  done
  echo "$1 did not become ready; last log lines:"; tail -30 "$RUN/$1.log"; return 1
}

stop() { # name command-pattern
  if alive "$1"; then
    local pid; pid="$(cat "$RUN/$1.pid")"
    # Guard against a recycled pid: only kill the program we started.
    if [[ "$(ps -o command= -p "$pid")" == *"$2"* ]]; then
      kill "$pid"
      for _ in $(seq 1 20); do kill -0 "$pid" 2>/dev/null || break; sleep 0.25; done
      echo "stopped $1 ($pid)"
    fi
  fi
  rm -f "$RUN/$1.pid"
}

case "${1:-}" in
  up)
    if alive api && alive web; then echo "already up: $WEB_URL"; exit 0; fi
    stop api runserver; stop worker process_imports; stop web next
    for p in "$API_PORT" "$WEB_PORT"; do
      if listening "$p"; then echo "port $p is taken by another process; set API_PORT/WEB_PORT"; exit 1; fi
    done
    if [[ "$(admin_sql "SELECT count(*) FROM pg_database WHERE datname='$DB'")" == "(0,)" ]]; then
      admin_sql "CREATE DATABASE $DB" >/dev/null
    fi
    manage migrate -v 0
    (umask 077; openssl rand -hex 16 >"$RUN/demo-password")
    export DEMO_PASSWORD="$(cat "$RUN/demo-password")"
    manage seed_demo
    manage seed_admins
    NEXT_CMD=dev
    if [[ "${PROD:-}" == 1 ]]; then
      NEXT_CMD=start
      (cd "$WEB" && node node_modules/next/dist/bin/next build) >"$RUN/build.log" 2>&1 || {
        echo "web build failed; last log lines:"; tail -30 "$RUN/build.log"; exit 1; }
    fi
    # exec, so that $! is the server itself and not a wrapper shell.
    (cd "$BE" && export POSTGRES_DB="$DB" CORS_ALLOWED_ORIGINS="$WEB_URL" PYTHONUNBUFFERED=1 &&
      exec "$PY" src/manage.py runserver "127.0.0.1:$API_PORT") >"$RUN/api.log" 2>&1 </dev/null &
    echo $! >"$RUN/api.pid"
    (cd "$BE" && export POSTGRES_DB="$DB" PYTHONUNBUFFERED=1 &&
      exec "$PY" src/manage.py process_imports) >"$RUN/worker.log" 2>&1 </dev/null &
    echo $! >"$RUN/worker.pid"
    (cd "$WEB" && export API_BASE_URL="$API_URL" API_TRUSTED_ORIGIN="$WEB_URL" &&
      exec node node_modules/next/dist/bin/next "${NEXT_CMD}" --port "$WEB_PORT") >"$RUN/web.log" 2>&1 </dev/null &
    echo $! >"$RUN/web.pid"
    if ! wait_url api "$API_URL/health/" || ! wait_url web "$WEB_URL/login"; then
      stop web next; stop worker process_imports; stop api runserver; exit 1
    fi
    echo "$WEB_PORT" >"$RUN/web.port"
    echo "api $API_URL"; echo "web $WEB_URL"; echo "logs $RUN/{api,worker,web}.log"
    ;;
  down)
    stop web next; stop worker process_imports; stop api runserver
    admin_sql "DROP DATABASE IF EXISTS $DB WITH (FORCE)" >/dev/null && echo "dropped $DB"
    rm -rf "$RUN/statements" "$RUN/demo-password"
    ;;
  status)
    for n in api worker web; do alive $n && echo "$n up ($(cat "$RUN/$n.pid"))" || echo "$n down"; done
    ;;
  manage) shift; manage "$@" ;;
  *) sed -n '2,9p' "$0"; exit 2 ;;
esac
