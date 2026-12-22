# One image per demo app, built with the app's own folder as the context:
#   docker build -f apps/Dockerfile apps/t2-api
# T4 has its own Dockerfile.
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.9 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
# index.htm[l]: only some apps have a page, and a pattern may match nothing.
COPY *.py index.htm[l] ./
RUN useradd --uid 10001 --no-create-home app && mkdir /data && chown app:app /data
USER app
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn", "--factory", "app:app_from_env", "--host", "0.0.0.0", "--port", "8000"]
