# syntax=docker/dockerfile:1
# MEDISCAN production image: one container serves the web app and the API on one origin.
#   docker build -t mediscan .        (or: docker compose up --build)
# History is stored in SQLite on the volume mounted at /data.

# ---------- 1. Build the frontend (React + Vite) ----------
FROM node:22-bookworm-slim AS frontend
WORKDIR /build/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---------- 2. Runtime (FastAPI + uvicorn) ----------
FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN groupadd --system mediscan \
    && useradd --system --gid mediscan --home-dir /app --shell /usr/sbin/nologin mediscan

WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install -r requirements.txt
COPY backend/alembic.ini ./
COPY backend/alembic ./alembic
COPY backend/app ./app
COPY --from=frontend /build/frontend/dist /app/frontend/dist
COPY deploy/start.sh /usr/local/bin/mediscan-start
RUN chmod 0755 /usr/local/bin/mediscan-start && mkdir -p /data && chown mediscan:mediscan /data

# Production defaults. Hosting platforms may override any of these.
ENV MEDISCAN_ENV=production \
    MEDISCAN_DATABASE_URL=sqlite:////data/mediscan.db \
    MEDISCAN_FRONTEND_DIST=/app/frontend/dist \
    MEDISCAN_CORS_ORIGINS="" \
    PORT=8000

VOLUME ["/data"]
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import os, urllib.request; urllib.request.urlopen('http://127.0.0.1:' + os.environ.get('PORT', '8000') + '/api/system/ready', timeout=4)" || exit 1

# The start script fixes /data ownership, drops to the 'mediscan' user and runs ONE uvicorn worker.
ENTRYPOINT ["mediscan-start"]
