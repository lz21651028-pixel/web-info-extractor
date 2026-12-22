FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /usr/local/bin/uv
WORKDIR /app
ENV UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1

# Cache locked third-party packages independently of source and test changes.
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --group dev --no-install-project

COPY README.md ./
COPY src/ src/
RUN uv sync --locked --group dev
COPY tests/ tests/
CMD ["uv", "run", "--no-sync", "pytest", "-q"]
