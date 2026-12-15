# MEDISCAN — Local setup guide

This guide takes you from a fresh laptop to MEDISCAN running on your own computer.
It covers **Windows (PowerShell)**, **macOS** and **Linux**. No accounts, API keys or
paid services are needed.

You will run two programs side by side, each in its own terminal window:

| Program | What it does | Address |
|---|---|---|
| **Backend** (Python, FastAPI) | Does the calculations and stores history in a small SQLite file | http://localhost:8000 |
| **Frontend** (Node.js, Vite) | The web app you use in the browser | http://localhost:5173 |

> In a hurry? Jump to the [Quick start](#quick-start). If anything fails, see
> [Common installation errors](#common-installation-errors) and [Troubleshooting](#troubleshooting).

---

## Contents

1. [Check that your computer is supported](#1-check-that-your-computer-is-supported)
2. [Install the prerequisites](#2-install-the-prerequisites)
3. [Quick start](#quick-start)
4. [Step-by-step installation](#4-step-by-step-installation)
5. [Local URLs](#5-local-urls)
6. [Configuration (optional)](#6-configuration-optional)
7. [Running the tests](#7-running-the-tests)
8. [Stopping the application](#8-stopping-the-application)
9. [Starting again next time](#9-starting-again-next-time)
10. [Updating your copy with Git](#10-updating-your-copy-with-git)
11. [Resetting the local database](#11-resetting-the-local-database)
12. [Common installation errors](#common-installation-errors)
13. [Troubleshooting](#troubleshooting)
14. [Alternative: run with Docker](#14-alternative-run-with-docker)

---

## 1. Check that your computer is supported

MEDISCAN's chemistry module uses **RDKit**, which is installed by `pip` as a ready-made package
("wheel"). The pinned version (`rdkit==2026.9.3`) is published only for these systems:

| System | Supported for the normal setup? |
|---|---|
| Windows 10/11 on a normal Intel/AMD (x64) processor | ✅ Yes |
| macOS on Apple Silicon (M1, M2, M3, M4 …) | ✅ Yes |
| Linux on x86_64 or ARM64 with glibc 2.28 or newer (e.g. Ubuntu 20.04+, Debian 10+, Fedora, Linux Mint 20+) | ✅ Yes |
| macOS on an **Intel** processor | ❌ No RDKit package — use [Docker](#14-alternative-run-with-docker) |
| Windows on an **ARM** processor (e.g. Snapdragon laptops) | ❌ No RDKit package — use [Docker](#14-alternative-run-with-docker) |
| Alpine Linux (musl) | ❌ No RDKit package |

All other Python packages (FastAPI, Pillow, NumPy …) are also installed as ready-made wheels on the
supported systems, so **you do not need a C compiler or any extra system libraries**.

How to check your processor:

- **Windows:** Settings → System → About → *System type* ("x64-based processor" is supported).
- **macOS:** Apple menu → About This Mac → *Chip* ("Apple M…" is supported; "Intel" is not).
- **Linux:** run `uname -m` (`x86_64` or `aarch64`) and `ldd --version` (first line shows the glibc version).

---

## 2. Install the prerequisites

You need three tools. Versions matter.

| Tool | Version | Why |
|---|---|---|
| **Python** | **3.12** | The backend is pinned and tested on 3.12 (`.python-version`). NumPy 2.5.5 needs 3.12 or newer, so 3.11 will **not** work. Newer versions (3.13+) are not tested. |
| **Node.js** | **22.12 or newer** (22 LTS recommended, see `.nvmrc`) | Required by `frontend/package.json` (`"engines": {"node": ">=22.12"}`) and by Vite 8. |
| **npm** | the version that comes with Node.js 22 (npm 10) | Installs the frontend packages from `frontend/package-lock.json`. |
| **Git** | any recent version | To download (clone) and update the project. |

### Windows

1. **Python 3.12** — download the Windows installer (64-bit) for the latest 3.12 release from
   https://www.python.org/downloads/windows/. In the first installer screen tick
   **"Add python.exe to PATH"**. The installer also adds the `py` launcher.
2. **Node.js** — download the **22.x LTS** Windows installer (`.msi`) from https://nodejs.org/ and
   run it with the default options. npm is included.
3. **Git** — download from https://git-scm.com/download/win and install with the default options.

Close and reopen PowerShell, then check:

```powershell
py -3.12 --version
```

```powershell
node --version
```

```powershell
npm --version
```

```powershell
git --version
```

You should see `Python 3.12.x`, `v22.x.x` (22.12 or higher) and version numbers for npm and Git.

### macOS (Apple Silicon)

1. **Git** — open Terminal and run `git --version`. If Git is missing, macOS offers to install the
   *Command Line Tools*; accept. (Or install Git from https://git-scm.com/download/mac.)
2. **Python 3.12** — install the macOS 64-bit universal installer for the latest 3.12 release from
   https://www.python.org/downloads/macos/. (Homebrew users can instead run `brew install python@3.12`.)
3. **Node.js** — install the **22.x LTS** macOS installer from https://nodejs.org/.
   (If you use `nvm`, run `nvm install` inside the project folder: it reads `.nvmrc`.)

Check in a new Terminal window:

```bash
python3.12 --version
```

```bash
node --version
```

```bash
npm --version
```

```bash
git --version
```

### Linux

1. **Git** — install with your package manager (Ubuntu/Debian: `sudo apt install git`).
2. **Python 3.12** with the `venv` module. On **Ubuntu 24.04** and newer, Python 3.12 is the system
   Python; add the venv package:

   ```bash
   sudo apt install python3.12 python3.12-venv
   ```

   On older distributions that do not offer Python 3.12, install it from https://www.python.org/downloads/
   or your distribution's recommended source.
3. **Node.js 22.12+** — many distributions ship an older Node.js. Install the 22.x LTS release from
   https://nodejs.org/ (or use `nvm install` inside the project folder, which reads `.nvmrc`).

Check:

```bash
python3.12 --version
```

```bash
node --version
```

```bash
npm --version
```

```bash
git --version
```

---

## Quick start

Use this if the prerequisites are installed. Explanations follow in [section 4](#4-step-by-step-installation).

### macOS / Linux

**Terminal 1 — backend**

```bash
git clone https://github.com/OmenDaArchitect/Mediscan.git
cd Mediscan/backend
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — frontend** (open a new terminal in the folder where you ran `git clone`)

```bash
cd Mediscan/frontend
npm ci
npm run dev
```

### Windows (PowerShell)

**Terminal 1 — backend**

```powershell
git clone https://github.com/OmenDaArchitect/Mediscan.git
cd Mediscan\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — frontend** (open a new PowerShell window in the folder where you ran `git clone`)

```powershell
cd Mediscan\frontend
npm ci
npm run dev
```

Then open **http://localhost:5173**. The badge in the sidebar should say **API online**.

---

## 4. Step-by-step installation

### 4.1 Clone the repository

Choose a folder for your projects (for example your Documents folder), open a terminal there and run:

```bash
git clone https://github.com/OmenDaArchitect/Mediscan.git
```

```bash
cd Mediscan
```

You now have this structure:

```
Mediscan/
├── backend/            Python API (FastAPI) — requirements.txt, requirements-dev.txt, app/, alembic/, tests/
├── frontend/           Web app (React + Vite) — package.json, package-lock.json, src/
├── docs/               Plans, progress log, screenshots
├── .env.example        Template for optional backend settings
├── Dockerfile, compose.yaml, render.yaml, deploy/   Production/Docker files (not needed for local development)
├── README.md
└── SETUP.md            This guide
```

Folder paths containing spaces are fine.

### 4.2 Backend: create and activate a virtual environment

A *virtual environment* (`.venv`) is a private folder for this project's Python packages, so they
do not interfere with anything else on your computer. Create it **inside `backend/`**.

macOS / Linux:

```bash
cd backend
```

```bash
python3.12 -m venv .venv
```

```bash
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
cd backend
```

```powershell
py -3.12 -m venv .venv
```

```powershell
.\.venv\Scripts\Activate.ps1
```

When the environment is active your prompt starts with `(.venv)`. Check that it uses Python 3.12:

```bash
python --version
```

> Windows: if activation fails with *"running scripts is disabled on this system"*, see
> [Common installation errors](#common-installation-errors).

### 4.3 Backend: install the Python packages

Still inside `backend/` with `(.venv)` active:

```bash
python -m pip install -r requirements-dev.txt
```

`requirements-dev.txt` installs everything in `requirements.txt` (FastAPI, uvicorn, SQLAlchemy,
Alembic, RDKit, Pillow, NumPy …) **plus** the test tools (pytest, httpx). All versions are pinned.
The download is a few hundred MB (RDKit is the largest) and usually takes a few minutes.

### 4.4 Backend: configuration (optional)

**The defaults work without any configuration.** If you want to change a setting, copy the
template into `backend/` as `.env` and edit it:

macOS / Linux (inside `backend/`):

```bash
cp ../.env.example .env
```

Windows (inside `backend\`):

```powershell
Copy-Item ..\.env.example .env
```

The backend reads `backend/.env` when it is started from the `backend/` folder. Never commit your
`.env` file (it is already listed in `.gitignore`). See [section 6](#6-configuration-optional)
for what each setting does.

### 4.5 Database: nothing to do

MEDISCAN uses a single SQLite file, **`backend/mediscan.db`**. You do not create it or run
migrations by hand: **every time the backend starts, it creates the file if needed and applies any
pending Alembic migrations automatically.** The first start prints lines like:

```
INFO     alembic.runtime.migration: Running upgrade  -> 0001, Create analysis_records table
INFO     alembic.runtime.migration: Running upgrade 0001 -> 0002, Add owner_hash to analysis_records for per-browser history
```

> Do not run `alembic upgrade head` yourself: `alembic.ini` intentionally contains no database
> address (the app supplies it from its settings), so the bare command has nothing to connect to.

### 4.6 Start the backend

Inside `backend/` with `(.venv)` active:

```bash
python -m uvicorn app.main:app --reload --port 8000
```

Wait for `Application startup complete.` Leave this terminal open — closing it stops the backend.
`--reload` restarts the server automatically when you edit Python files.

Check it in your browser: http://localhost:8000/api/system/status should show `"status":"ok"`.

### 4.7 Frontend: install and start (second terminal)

Open a **new** terminal window, go to the project folder, then:

```bash
cd frontend
```

```bash
npm ci
```

```bash
npm run dev
```

`npm ci` installs the exact package versions from `package-lock.json` (needed once, and again after
updates). `npm run dev` starts the Vite development server and prints:

```
  ➜  Local:   http://localhost:5173/
```

### 4.8 Open MEDISCAN

Open **http://localhost:5173**. The sidebar badge shows **API online** when the frontend can reach
the backend. Try a sample in each module (for example *Aspirin* in MEDISCAN CHEM).

The frontend forwards every `/api/...` request to the backend at `http://127.0.0.1:8000`, so
**both terminals must stay open** while you use the app.

---

## 5. Local URLs

| What | Address | Notes |
|---|---|---|
| **Web app (frontend)** | http://localhost:5173 | Use this one. |
| **Backend API** | http://localhost:8000 | JSON only, e.g. http://localhost:8000/api/system/status |
| **API documentation (Swagger UI)** | http://localhost:8000/docs | Available in development (the default). |
| **API documentation (ReDoc)** | http://localhost:8000/redoc | Same, alternative layout. |
| **Readiness check** | http://localhost:8000/api/system/ready | `{"status":"ok"}` when the database answers. |

The API documentation is turned **off** when `MEDISCAN_ENV=production` unless
`MEDISCAN_API_DOCS=true` is set. Open the docs on port **8000**, not 5173.

---

## 6. Configuration (optional)

All backend settings are environment variables starting with `MEDISCAN_`, read from your shell or
from `backend/.env`. They are listed in `.env.example`. For local development you normally change none.

| Variable | Default | What it does |
|---|---|---|
| `MEDISCAN_ENV` | `development` | `production` turns on strict start-up checks; keep `development` locally. |
| `MEDISCAN_LOG_LEVEL` | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` or `CRITICAL`. |
| `MEDISCAN_DATABASE_URL` | `sqlite:///./mediscan.db` | Database file. Relative paths are resolved from `backend/`. |
| `MEDISCAN_CORS_ORIGINS` | `http://localhost:5173,http://127.0.0.1:5173` | Only matters if a browser calls the API directly. |
| `MEDISCAN_MAX_UPLOAD_MB` | `10` | Largest HEALTH image upload. |
| `MEDISCAN_MAX_IMAGE_MEGAPIXELS` | `40` | Largest HEALTH image size. |
| `MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE` | `20` | HEALTH uploads per minute per computer. |
| `MEDISCAN_HEALTH_MAX_CONCURRENT` | `2` | HEALTH analyses running at once. |
| `MEDISCAN_API_DOCS` | automatic (on in development) | `true`/`false` forces the API docs on or off. |
| `MEDISCAN_COOKIE_SECURE` | automatic (off in development) | Leave unset locally. |
| `MEDISCAN_FRONTEND_DIST` | unset | Only for serving a built frontend from the backend (production/Docker). Leave unset locally. |

**Frontend:** the development server sends `/api` requests to `http://127.0.0.1:8000`. If you run
the backend on a different port, set `MEDISCAN_API_URL` **in the terminal** before `npm run dev`
(it is not read from a `.env` file). Example for port 8001:

macOS / Linux:

```bash
MEDISCAN_API_URL=http://127.0.0.1:8001 npm run dev
```

Windows (PowerShell):

```powershell
$env:MEDISCAN_API_URL = "http://127.0.0.1:8001"
```

```powershell
npm run dev
```

---

## 7. Running the tests

Backend — inside `backend/` with `(.venv)` active:

```bash
python -m pytest
```

Tests use a temporary database, so your own `mediscan.db` is never touched.

Frontend — inside `frontend/`:

```bash
npm test
```

Type-check and production build — inside `frontend/`:

```bash
npm run build
```

The tests do not need the servers to be running.

---

## 8. Stopping the application

- In **each** terminal (backend and frontend), press **Ctrl + C**. On Windows, if PowerShell asks
  *"Terminate batch job (Y/N)?"*, type `Y` and press Enter.
- To leave the Python virtual environment, run:

  ```bash
  deactivate
  ```

Your history stays in `backend/mediscan.db` and is there again next time.

---

## 9. Starting again next time

You only install once. Next time:

**Terminal 1 — backend**

macOS / Linux:

```bash
cd Mediscan/backend
source .venv/bin/activate
python -m uvicorn app.main:app --reload --port 8000
```

Windows (PowerShell):

```powershell
cd Mediscan\backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --port 8000
```

**Terminal 2 — frontend**

```bash
cd Mediscan/frontend
npm run dev
```

(Use `\` instead of `/` in the path on Windows.)

---

## 10. Updating your copy with Git

1. Stop both servers (Ctrl + C).
2. From the `Mediscan` folder, download the latest version of `main`:

   ```bash
   git switch main
   ```

   ```bash
   git pull
   ```

   If Git refuses because you changed files yourself, run `git status` to see them. Commit them on a
   branch, or undo them with `git restore <file>` if you do not need them.
3. Update the backend packages (inside `backend/`, `(.venv)` active):

   ```bash
   python -m pip install -r requirements-dev.txt
   ```

4. Update the frontend packages (inside `frontend/`):

   ```bash
   npm ci
   ```

5. Start both servers again ([section 9](#9-starting-again-next-time)). Database migrations are
   applied automatically when the backend starts.

> After updating from a version older than per-browser history (migration `0002`), analyses you
> saved earlier no longer appear in History: they belong to no browser. Reset the database if you
> want a clean start.

---

## 11. Resetting the local database

Deleting the database removes **all** saved history on your computer. The app itself is not affected.

1. Stop the backend (Ctrl + C in its terminal). Do not delete the file while the backend runs.
2. Optional: keep a backup by copying `backend/mediscan.db` somewhere else first.
3. Delete the file — inside `backend/`:

   macOS / Linux:

   ```bash
   rm mediscan.db
   ```

   Windows (PowerShell):

   ```powershell
   Remove-Item mediscan.db
   ```

4. Start the backend again. It creates a new, empty `mediscan.db` and applies all migrations.

Only delete `backend/mediscan.db`. Never delete the `alembic/` folder or files in `alembic/versions/`:
those are the migration scripts, not data.

---

## Common installation errors

| Message | Cause | Fix |
|---|---|---|
| `py : The term 'py' is not recognized` (Windows) | Python's launcher is not installed | Install Python 3.12 from python.org (see [section 2](#windows)). If `python --version` already shows 3.12, use `python -m venv .venv` instead. |
| `.\.venv\Scripts\Activate.ps1 cannot be loaded because running scripts is disabled on this system` (Windows) | PowerShell blocks scripts by default | Run `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser`, answer `Y`, then activate again. Alternatively skip activation and call the environment's Python directly: `.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000`. |
| `The virtual environment was not successfully created because ensurepip is not available` (Ubuntu/Debian) | The venv module is a separate package | `sudo apt install python3.12-venv`, delete the half-made `.venv` folder, and create it again. |
| `python3.12: command not found` | Python 3.12 is not installed (or not on PATH) | Install it ([section 2](#2-install-the-prerequisites)) and open a new terminal. |
| `ERROR: Could not find a version that satisfies the requirement rdkit==2026.9.3` | Your system has no RDKit package for this version (Intel Mac, Windows on ARM, Alpine) **or** the venv is not Python 3.12 | Check `python --version` inside the venv. If it is 3.12, your computer is not supported for the normal setup: use [Docker](#14-alternative-run-with-docker). |
| pip tries to *build* NumPy or another package from source and fails | The virtual environment uses the wrong Python (for example 3.11) | Delete `.venv`, recreate it with Python 3.12, install again. |
| `No module named uvicorn` | The virtual environment is not active (or packages are not installed) | Activate `.venv` (you should see `(.venv)`), then run `python -m pip install -r requirements-dev.txt`. |
| `ModuleNotFoundError: No module named 'app'` | uvicorn was started outside the `backend/` folder | `cd backend` first, then start uvicorn. |
| `npm error ... EBADENGINE` warning or Vite says it requires Node.js 20.19+ or 22.12+ | Node.js is too old | Install Node.js 22 LTS ([section 2](#2-install-the-prerequisites)), then delete `frontend/node_modules` and run `npm ci` again. |
| `npm ci` fails because `package-lock.json` is missing or out of date | You are not in `frontend/`, or the lock file was changed by hand | `cd frontend`. If you changed `package-lock.json` yourself, restore it with `git restore package-lock.json`. |
| `'git' is not recognized` / `git: command not found` | Git is not installed or the terminal was opened before installing it | Install Git and open a new terminal. |

---

## Troubleshooting

**The sidebar says "API offline" / "Cannot reach the MEDISCAN server".**
The backend is not running or not on port 8000. Check terminal 1 for errors, make sure it says
`Uvicorn running on http://127.0.0.1:8000`, then click the badge to re-check.

**`error while attempting to bind on address ('127.0.0.1', 8000)` / "address already in use" when starting the backend.**
Something already uses port 8000 — often another MEDISCAN backend you forgot to stop. Stop it with
Ctrl + C in its terminal. Or start this one on another port (`--port 8001`) and start the frontend
with `MEDISCAN_API_URL` pointing to it ([section 6](#6-configuration-optional)).

**Vite says `Port 5173 is in use, trying another one...` and opens on 5174.**
Another program uses 5173. MEDISCAN works on the new port: open the address Vite prints.

**Vite stops with `Found another Vite dev process for this project`.**
The frontend is already running in another terminal. Use that one, or stop it with Ctrl + C first.

**My history is empty, or a teammate cannot see my analyses.**
History is linked to your **browser** (a cookie), not to a user account. A different browser,
a private window, or clearing cookies shows an empty history; teammates on their own computers each
have their own database. This is expected. See "History and privacy" in the README.

**HEALTH says "You have reached the limit of 20 image analyses per minute".**
Wait the number of seconds shown. For heavy local testing you can raise
`MEDISCAN_HEALTH_RATE_LIMIT_PER_MINUTE` in `backend/.env` and restart the backend.

**The backend stopped with "MEDISCAN cannot start".**
The message lists each configuration problem (for example an invalid log level or a production
database path). Fix the value in `backend/.env` or remove the line to use the default. Keep
`MEDISCAN_ENV=development` for local work.

**I changed `backend/.env` but nothing happened.**
Restart the backend (`--reload` only watches Python files), and make sure you start it from inside
`backend/` — that is where `.env` is read.

**http://localhost:5173/docs shows MEDISCAN's "not found" page.**
The API documentation lives on the backend: http://localhost:8000/docs.

Still stuck? Copy the **full** error message from the terminal and share it with the team.

---

## 14. Alternative: run with Docker

Use this if your computer is not supported for the normal setup (Intel Mac, Windows on ARM),
or if you just want to try MEDISCAN without installing Python and Node.js. It runs the same image
used for deployment, in **production mode**: one address, no API docs, history kept in a Docker volume.

1. Install **Docker Desktop** from https://www.docker.com/products/docker-desktop/ and start it.
2. **Windows only:** clone with Unix line endings, so the container's start-up script works:

   ```powershell
   git clone -c core.autocrlf=false https://github.com/OmenDaArchitect/Mediscan.git
   ```

   (macOS/Linux: the normal `git clone` is fine.)
3. From the `Mediscan` folder:

   ```bash
   docker compose up --build
   ```

4. Open **http://localhost:8000** (not 5173). The first build takes several minutes.
   Production mode stores the history cookie with the `Secure` flag. This was tested in Chromium
   (Chrome/Edge), which accepts it on `http://localhost`. If saved analyses do not appear in History
   in another browser, use Chrome or Edge for the Docker setup.
5. Stop with Ctrl + C, or from another terminal:

   ```bash
   docker compose down
   ```

   History is kept in the `mediscan-data` volume. `docker compose down -v` deletes it (a reset).

Docker is not needed for normal development; use sections 3–9 when you want to edit the code with
automatic reloading.
