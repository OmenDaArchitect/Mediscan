# MEDISCAN

A unified scientific and technical analysis platform with Health, Chemistry, Laboratory and Engineering modules.

**One platform. Four specialised analysis engines. One consistent experience.**

> Educational prototype. MEDISCAN does not diagnose disease, recommend medication, certify
> laboratory measurements or approve engineering designs, and it does not replace specialist
> tools such as PubChem, SwissADME, LIMS products or MatWeb.

## Current status: Phase 8 — Successfully deployed on Render

Live website: https://mediscan-dqo1.onrender.com

| Module | What works | Notes |
|---|---|---|
| MEDISCAN CHEM | SMILES validation (RDKit), descriptors, Lipinski rule-of-five, 2D structure | |
| MEDISCAN LAB | Solution preparation, dilution, concentration conversion, Beer–Lambert, replicate statistics, unit converter | Formula and steps shown for every result |
| MEDISCAN ENGINEER | Stress and strain, force and motion, work/power/torque, thermal expansion, unit converter, material browser | Material catalogue is **empty, awaiting verified data** |
| MEDISCAN HEALTH | JPEG/PNG upload, file validation, technical image-quality indicators | **Not a diagnosis**; images are never stored |

Every result can be saved to History, reopened, printed and downloaded as a JSON report.
History is **per browser**: see [History and privacy](#history-and-privacy).
See [`docs/PROGRESS.md`](docs/PROGRESS.md) for what was tested and known limitations.

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript 5.9, Vite 8, Tailwind CSS 4, Lucide icons, React Router |
| Backend | Python 3.12, FastAPI, Pydantic, SQLAlchemy + SQLite + Alembic, RDKit, Pillow, NumPy |
| Tests | pytest (backend), Vitest + Testing Library (frontend), Playwright (manual browser checks) |

## Run MEDISCAN on your computer

**Full instructions for Windows, macOS and Linux — prerequisites, configuration, updating,
resetting the database and troubleshooting — are in [SETUP.md](SETUP.md).**

### Prerequisites

| Tool | Version |
|---|---|
| Python | **3.12** (3.11 does not work; newer versions are untested) |
| Node.js / npm | **Node.js 22.12 or newer** (22 LTS recommended) with its bundled npm |
| Git | any recent version |

No compiler or extra system libraries are needed: every Python package, including RDKit, installs
as a ready-made wheel on **Windows x64**, **macOS on Apple Silicon** and **Linux x86_64/ARM64
(glibc 2.28+)**. RDKit 2026.9.3 has no package for Intel Macs or Windows on ARM; use the
[Docker option in SETUP.md](SETUP.md#14-alternative-run-with-docker) there.

### Quick start — macOS / Linux

Terminal 1 (backend):

```bash
git clone https://github.com/OmenDaArchitect/Mediscan.git
cd Mediscan/backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

Terminal 2 (frontend, from the folder where you cloned):

```bash
cd Mediscan/frontend
npm ci
npm run dev
```

### Quick start — Windows (PowerShell)

Terminal 1 (backend):

```powershell
git clone https://github.com/OmenDaArchitect/Mediscan.git
cd Mediscan\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

Terminal 2 (frontend, from the folder where you cloned):

```powershell
cd Mediscan\frontend
npm ci
npm run dev
```

### Local addresses

| What | Address |
|---|---|
| Web app | http://localhost:5173 |
| Backend API | http://localhost:8000 (e.g. `/api/system/status`) |
| API documentation | http://localhost:8000/docs (development only; off in production unless `MEDISCAN_API_DOCS=true`) |

The sidebar badge shows **API online** when the web app can reach the backend; the frontend dev
server forwards every `/api/...` request to port 8000, so keep both terminals open. The SQLite
database `backend/mediscan.db` is created and migrated automatically when the backend starts, and
no configuration is required (optional settings: copy `.env.example` to `backend/.env`).
Stop either server with **Ctrl + C**.

## Running the tests

Backend (inside `backend/`, venv active):

```bash
python -m pytest
```

Frontend (inside `frontend/`):

```bash
npm test
```

Type-check and production build (inside `frontend/`):

```bash
npm run build
```

## Project structure

```
backend/   FastAPI app: routes → schemas → services → domain (see docs/PHASE0_PLAN.md §3–5)
frontend/  React app: app shell, pages, shared components, API client
docs/      Plan, progress log and screenshots
deploy/    Container start-up script (Docker/Render)
SETUP.md   Step-by-step local setup for Windows, macOS and Linux
```

## API

Interactive documentation: http://localhost:8000/docs

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/system/status` | API status: app name, version (environment and Python version in development only) |
| GET | `/api/system/ready` | Readiness check for hosting: 200 when the history database answers, otherwise 503 |
| GET | `/api/system/modules` | The four modules with descriptions, scope limits and feature status |
| POST | `/api/chemistry/analyze` | Analyse one SMILES string |
| GET, POST | `/api/laboratory/units`, `/api/laboratory/{calculator}` | LAB unit lists and the six calculators |
| GET, POST | `/api/engineering/units`, `/api/engineering/{calculator}` | ENGINEER unit lists, unit converter and four calculators |
| GET, POST | `/api/engineering/materials/status`, `/api/engineering/materials`, `/api/engineering/materials/compare` | Material catalogue status, list and comparison |
| GET | `/api/health/limits` | Accepted image formats and size limits |
| POST | `/api/health/image-quality` | Image-quality indicators; send the image as the raw body (`Content-Type: image/jpeg` or `image/png`) |
| GET, DELETE | `/api/history`, `/api/history/{id}`, `/api/history/{id}/report.json` | This browser's saved analyses and JSON reports |

### MEDISCAN HEALTH: privacy and limits

- JPEG or PNG only, decided from the file contents; at most 10 MB (`MEDISCAN_MAX_UPLOAD_MB`) and
  40 megapixels (`MEDISCAN_MAX_IMAGE_MEGAPIXELS`); both sides at least 32 px; single-frame images only.
- At most 20 uploads per minute per client IP (`MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE`) and two
  analyses at the same time (`MEDISCAN_HEALTH_MAX_CONCURRENT`). Over either limit the API answers
  HTTP 429 (`RATE_LIMITED`) with a `Retry-After` header. Other modules are not limited.
- The image is read into memory, analysed and discarded. It is **never written to disk or the
  database**. The file name is not sent by the browser, and EXIF metadata (including GPS) is not read
  into results. History keeps only the results plus the image's format, byte size and dimensions.
- The browser preview is a temporary object URL, released when the file changes, is removed or
  the page is left.
- Indicators (brightness, contrast, tonal range, clipping, sharpness, entropy) use general rules of
  thumb that are **not validated for medical images**. MEDISCAN HEALTH does not diagnose, detect
  disease or interpret what an image shows.

Errors always use the shape `{"status": "error", "error": {"code", "message", "field"}}`.

## History and privacy

- The first API call from a browser gets a random identifier in a cookie (`mediscan_browser`,
  256 random bits from the server, `HttpOnly`, `SameSite=Lax`, `Secure` in production). The database
  stores only a SHA-256 hash of it next to each saved analysis.
- A browser can list, reopen, download and delete **only its own** analyses. "Clear history"
  deletes only that browser's analyses. Another browser's analysis answers "not found".
- **This is browser-level separation, not authentication.** Anyone using the same browser profile
  sees the same history; clearing cookies or switching browser loses access to it (the records stay
  in the database but are no longer reachable). It is **not a secure environment for medical or
  other sensitive data**: do not enter names, identifiers or personal health information.
- Analyses saved before per-browser history (database migration `0002`) belong to no browser
  and are no longer shown.

## Deployment

MEDISCAN deploys as **one Docker container** that serves the web app and the API on **one origin**
(FastAPI serves the built frontend; any non-API page such as `/modules/health` returns the app, so
refreshes and bookmarks work). History lives in SQLite on a **persistent disk mounted at `/data`**.

Always run **exactly one server process** (one container, one uvicorn worker): SQLite, the
start-up database migration and the in-memory upload limits all assume it. Do not scale out.

### Production settings

The Docker image already sets the first three; the rest have safe defaults.

| Variable | Production value | Purpose |
|---|---|---|
| `MEDISCAN_ENV` | `production` | Turns on the production checks and defaults below |
| `MEDISCAN_DATABASE_URL` | `sqlite:////data/mediscan.db` | Absolute path (four slashes) on the persistent disk |
| `MEDISCAN_FRONTEND_DIST` | `/app/frontend/dist` | Built frontend served by the API |
| `MEDISCAN_API_DOCS` | unset (off) | `true` re-enables `/docs`, `/redoc`, `/openapi.json` |
| `MEDISCAN_COOKIE_SECURE` | unset (on) | History cookie only over HTTPS |
| `MEDISCAN_LOG_LEVEL` | `INFO` | |
| `MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE` | `20` | HEALTH uploads per client IP per minute |
| `MEDISCAN_HEALTH_MAX_CONCURRENT` | `2` | HEALTH analyses running at once |
| `MEDISCAN_CORS_ORIGINS` | empty | Not needed on one origin |
| `PORT` | set by the host (default 8000) | Port uvicorn listens on |

No secrets or API keys are needed. In production the server **refuses to start** (and says why)
if the database path is relative or in memory, the database folder is missing or not writable,
or the built frontend is missing.

Start-up command inside the image (`deploy/start.sh`), shown for reference:

```bash
uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --workers 1 --proxy-headers --forwarded-allow-ips "*"
```

`--proxy-headers` lets the per-IP upload limit see the real client address behind the hosting
platform's HTTPS proxy. The container starts as root only to make `/data` writable, then runs as
the unprivileged `mediscan` user.

### Rehearse production locally (Docker Compose)

From the repository root:

```bash
docker compose up --build
```

Open http://localhost:8000. History is kept in the `mediscan-data` volume across restarts. Stop with:

```bash
docker compose down
```

Add `-v` to that command to delete the history volume as well.

### Deploy to Render

`render.yaml` describes the service: one Docker web service, **one instance**, a **1 GB disk at
`/data`**, health check `/api/system/ready`, production variables, automatic deploys off. Render
provides HTTPS and sets `PORT`. Persistent disks require a paid instance type.

1. In Render, choose **New → Blueprint** and select this repository and branch. Render reads
   `render.yaml`. (Check the field names against Render's current Blueprint documentation.)
2. Confirm the plan, the disk (`mediscan-data`, mount path `/data`) and the variables, then create.
3. After the first deploy, open `https://<your-service>.onrender.com/api/system/ready`: it should
   answer `{"status":"ok"}`. Then open the site, run one analysis per module and reopen it from History.
4. Redeploy manually (**Manual Deploy**) when you want to release a new version; the disk keeps history.

**Backups:** copy `/data/mediscan.db` regularly, for example from the Render shell with
`python -c "import sqlite3; sqlite3.connect('/data/mediscan.db').backup(sqlite3.connect('/data/backup.db'))"`
and download it, or use Render's disk snapshots.
