# Developer Guide

This document collects developer-facing setup, validation, database, and deployment notes for Thumb Ledger.

## Stack

- Backend: FastAPI, SQLAlchemy, Alembic, PostgreSQL
- Frontend: Vue 3, Pinia, vue-i18n, Vuetify, Vite
- Tests: pytest, Hypothesis, Vitest, Vue Test Utils
- Runtime: Docker Compose, nginx, optional Cloudflare Zero Trust Tunnel

## Local Development

### With VS Code Dev Containers

1. Copy environment defaults:

   ```bash
   cp .env.example .env
   ```

2. Open the project in VS Code.
3. Run `Dev Containers: Reopen in Container`.

The dev container starts backend, frontend, PostgreSQL, and Mailpit.

### Without Dev Containers

```bash
cp .env.example .env
docker compose -f docker-compose.dev.yml up --build
```

Useful local endpoints:

| Service | URL |
| --- | --- |
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API docs | http://localhost:8000/docs |
| Mailpit | http://localhost:8025 |
| PostgreSQL | localhost:5432 |

## Validation

Run validation inside the dev containers when possible.

```bash
docker compose -f docker-compose.dev.yml exec -T backend pytest -q
docker compose -f docker-compose.dev.yml exec -T frontend npm run typecheck
docker compose -f docker-compose.dev.yml exec -T frontend npm test -- --run
```

## Database Migrations

From the backend container or a backend shell with dependencies installed:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
alembic downgrade -1
```

The backend also runs `alembic upgrade head` during application startup.

## Production Deployment

Production compose expects frontend assets to already exist in `frontend/dist`. Build them locally or in CI, commit or upload the generated `dist` according to the release branch workflow, then deploy on the server.

Build frontend assets locally from PowerShell:

```powershell
docker run --rm -v "${PWD}:/app" -w /app/frontend node:22-alpine sh -lc "npm ci && npm run build"
```

Deploy on the server:

```bash
cp .env.example .env.prod
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml logs -f
```

Required production environment values include:

```env
APP_ENV=production
SECRET_KEY=<strong random secret>
ALLOWED_ORIGINS=https://your-domain.example
TUNNEL_TOKEN=<cloudflare tunnel token, if using cloudflared>
```

Never commit production secret files.

## Cloudflare Tunnel

The recommended setup is token-based Cloudflare Tunnel managed by Docker Compose, not a host-level `cloudflared` systemd service.

In the Cloudflare Zero Trust dashboard, configure a public hostname that points to:

```text
Service: http://nginx:80
```

`nginx` is the Docker Compose service name on the internal Docker network.

If an old host-level service exists, remove it before using the compose-managed tunnel:

```bash
sudo cloudflared service uninstall || true
sudo systemctl disable --now cloudflared || true
sudo systemctl daemon-reload
```

## Repository Notes

- User-facing text belongs in the i18n locale files.
- Source comments and docstrings should be written in English.
- README is for general users; keep developer details in this file.
- Specifications under `.specs/` should be maintained in English.
