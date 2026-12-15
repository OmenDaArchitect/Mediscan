# MEDISCAN

A unified scientific and technical analysis platform with Health, Chemistry, Laboratory and Engineering modules.

**One platform. Four specialised analysis engines. One consistent experience.**

> Educational prototype. MEDISCAN does not diagnose disease, recommend medication, certify
> laboratory measurements or approve engineering designs, and it does not replace specialist
> tools such as PubChem, SwissADME, LIMS products or MatWeb.

## Current status: Phase 1 (foundation)

The application shell, dashboard, navigation, design system and frontend ↔ backend connection
work. **The four analysis engines are not implemented yet**; each module page shows its planned
features clearly labelled "Planned". See [`docs/PROGRESS.md`](docs/PROGRESS.md).

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript 5.9, Vite 8, Tailwind CSS 4, Lucide icons, React Router |
| Backend | Python 3.12, FastAPI, Pydantic |
| Tests | pytest (backend), Vitest + Testing Library (frontend), Playwright (manual browser checks) |

## Requirements

- **Python 3.12** (`python3.12 --version`)
- **Node.js 22.12 or newer** (`node --version`) and npm
- Git

## Setup (first time only)

Clone the repository:

```bash
git clone https://github.com/OmenDaArchitect/Mediscan.git
```

```bash
cd Mediscan
```

### Backend

```bash
cd backend
```

Create a virtual environment (an isolated place for this project's Python packages):

```bash
python3.12 -m venv .venv
```

Activate it — macOS/Linux:

```bash
source .venv/bin/activate
```

Windows (PowerShell):

```bash
.venv\Scripts\Activate.ps1
```

Install the pinned packages:

```bash
pip install -r requirements-dev.txt
```

Optional: copy the settings template (defaults work without it):

```bash
cp ../.env.example .env
```

### Frontend

In a second terminal, from the repository root:

```bash
cd frontend
```

```bash
npm ci
```

## Running the app (two terminals)

**Terminal 1 — backend** (inside `backend/`, virtual environment activated):

```bash
uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — frontend** (inside `frontend/`):

```bash
npm run dev
```

Open http://localhost:5173. The sidebar badge shows **API online** when the frontend can reach
the backend. Interactive API documentation is at http://localhost:8000/docs.

The frontend dev server forwards every `/api/...` request to the backend on port 8000, so both
must be running.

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
```

## API (Phase 1)

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/system/status` | API health check: app name, version, Python version |
| GET | `/api/system/modules` | The four modules with descriptions, scope limits and feature status |

Errors always use the shape `{"status": "error", "error": {"code", "message", "field"}}`.
