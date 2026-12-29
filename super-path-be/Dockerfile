# One image for the API and the import worker; the worker only changes the command.
FROM python:3.13-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

FROM python:3.13-slim
ENV PATH=/app/.venv/bin:$PATH PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=sucore.settings.environments.production \
    STATEMENT_STORAGE_DIR=/data/statements
WORKDIR /app
# A volume mounted here takes over its owner, so the app can write to it.
RUN useradd --system app && install -d -o app /data/statements
COPY --from=build /app/.venv .venv
COPY locale locale
COPY src src
# Settings need these values to load, but collecting files uses none of them.
RUN DJANGO_SECRET_KEY=build POSTGRES_DB=- POSTGRES_USER=- POSTGRES_PASSWORD=- \
    python src/manage.py collectstatic --no-input
USER app
EXPOSE 8000
# The number of workers comes from WEB_CONCURRENCY.
CMD ["gunicorn", "--chdir", "src", "--bind", "0.0.0.0:8000", "--worker-tmp-dir", "/dev/shm", "sucore.wsgi"]
