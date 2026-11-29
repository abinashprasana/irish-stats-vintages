# The read only API. The database is built into the image from the committed data.
FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:0.12.19 /uv /bin/uv
WORKDIR /app
ENV UV_NO_CACHE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never VINTAGE_DATA=/app/data PATH=/app/.venv/bin:$PATH

# Dependencies first, so a change to the data or the code does not reinstall them.
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-default-groups --no-install-project
COPY src src
RUN uv sync --frozen --no-default-groups

COPY config config
COPY dbt dbt
COPY data data
# dbt tests run here too, so data that fails them is never served.
RUN python -m vintage.ingest && dbt build --project-dir dbt --profiles-dir dbt

RUN useradd --create-home app
USER app
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn vintage.api.app:app --host 0.0.0.0 --port ${PORT:-8000}"]
