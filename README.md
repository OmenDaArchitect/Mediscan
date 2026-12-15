# MEDISCAN

A unified scientific and technical analysis platform with Health, Chemistry, Laboratory and Engineering modules.

**One platform. Four specialised analysis engines. One consistent experience.**

> Educational prototype. MEDISCAN does not diagnose disease, recommend medication, certify
> laboratory measurements or approve engineering designs, and it does not replace specialist
> tools such as PubChem, SwissADME, LIMS products or MatWeb.

## Current status: Phase 6 complete (all four modules)

| Module | What works | Notes |
|---|---|---|
| MEDISCAN CHEM | SMILES validation (RDKit), descriptors, Lipinski rule-of-five, 2D structure | |
| MEDISCAN LAB | Solution preparation, dilution, concentration conversion, Beer–Lambert, replicate statistics, unit converter | Formula and steps shown for every result |
| MEDISCAN ENGINEER | Stress and strain, force and motion, work/power/torque, thermal expansion, unit converter, material browser | Material catalogue is **empty, awaiting verified data** |
| MEDISCAN HEALTH | JPEG/PNG upload, file validation, technical image-quality indicators | **Not a diagnosis**; images are never stored |

Every result can be saved to History, reopened, printed and downloaded as a JSON report.
See [`docs/PROGRESS.md`](docs/PROGRESS.md) for what was tested and known limitations.

| Layer | Technology |
|---|---|
| Frontend | React 19, TypeScript 5.9, Vite 8, Tailwind CSS 4, Lucide icons, React Router |
| Backend | Python 3.12, FastAPI, Pydantic, SQLAlchemy + SQLite + Alembic, RDKit, Pillow, NumPy |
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

## API

Interactive documentation: http://localhost:8000/docs

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/system/status` | API health check: app name, version, Python version |
| GET | `/api/system/modules` | The four modules with descriptions, scope limits and feature status |
| POST | `/api/chemistry/analyze` | Analyse one SMILES string |
| GET, POST | `/api/laboratory/units`, `/api/laboratory/{calculator}` | LAB unit lists and the six calculators |
| GET, POST | `/api/engineering/units`, `/api/engineering/{calculator}` | ENGINEER unit lists, unit converter and four calculators |
| GET, POST | `/api/engineering/materials/status`, `/api/engineering/materials`, `/api/engineering/materials/compare` | Material catalogue status, list and comparison |
| GET | `/api/health/limits` | Accepted image formats and size limits |
| POST | `/api/health/image-quality` | Image-quality indicators; send the image as the raw body (`Content-Type: image/jpeg` or `image/png`) |
| GET, DELETE | `/api/history`, `/api/history/{id}`, `/api/history/{id}/report.json` | Saved analyses and JSON reports |

### MEDISCAN HEALTH: privacy and limits

- JPEG or PNG only, decided from the file contents; at most 10 MB (`MEDISCAN_MAX_UPLOAD_MB`) and
  40 megapixels (`MEDISCAN_MAX_IMAGE_MEGAPIXELS`); both sides at least 32 px; single-frame images only.
- The image is read into memory, analysed and discarded. It is **never written to disk or the
  database**. The file name is not sent by the browser, and EXIF metadata (including GPS) is not read
  into results. History keeps only the results plus the image's format, byte size and dimensions.
- The browser preview is a temporary object URL, released when the file changes, is removed or
  the page is left.
- Indicators (brightness, contrast, tonal range, clipping, sharpness, entropy) use general rules of
  thumb that are **not validated for medical images**. MEDISCAN HEALTH does not diagnose, detect
  disease or interpret what an image shows.

Errors always use the shape `{"status": "error", "error": {"code", "message", "field"}}`.
