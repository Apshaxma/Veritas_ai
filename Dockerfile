FROM ghcr.io/astral-sh/uv:0.11.21 AS uv
FROM python:3.13-slim
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev
COPY app.py main.py ./
COPY veritas ./veritas
COPY fixtures ./fixtures
COPY assets ./assets
RUN useradd --system --uid 10001 researcher && mkdir /data && chown researcher /data
USER 10001
ENV VERITAS_DB=/data/veritas.sqlite
EXPOSE 8000
CMD ["/app/.venv/bin/uvicorn","app:app","--host","0.0.0.0","--port","8000","--no-access-log"]
