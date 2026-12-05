FROM node:26.13.1-trixie-slim AS frontend-build

WORKDIR /frontend

RUN npm install --global pnpm@12.21.0

COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

COPY frontend/ ./
RUN pnpm run build

FROM python:3.14-slim-trixie

COPY --from=ghcr.io/astral-sh/uv:0.13.9 /uv /uvx /bin/

WORKDIR /app
ENV PATH="/app/.venv/bin:$PATH"


COPY backend/pyproject.toml backend/uv.lock README.md ./
COPY backend/app/ ./app/
COPY config.toml ./
COPY --from=frontend-build /frontend/dist/ ./frontend/dist/

RUN uv sync --locked --no-dev --no-editable

CMD ["/app/.venv/bin/python", "-m", "app.main"]
