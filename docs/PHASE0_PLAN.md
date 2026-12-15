# MEDISCAN — Phase 0: Audit, Architecture and Implementation Plan

Status: **Committed to repository; decisions D2–D9 (see chat) still awaiting confirmation** (Quality Gates A and B)
Date: 2026-12-15

---

## 1. Audit findings

### 1.1 Project directory
- `/home/user` was **empty**. There is no existing code, no Git repository and no conflicting files.
  Nothing will be overwritten.
- This session runs in a **temporary cloud container**. Files here are lost when the session ends
  unless they are pushed to GitHub. A GitHub repository is therefore needed before Phase 1 ends
  (see Decision D1).

### 1.2 Tools available in this environment
| Tool | Version found | Notes |
|---|---|---|
| Python | 3.11, 3.12, 3.13.18 (default) | **Recommend 3.12** — the brief says 3.11/3.12; all libraries verified on 3.12 |
| Node.js | 22.23.5 | Meets Vite's requirement (Node 20.19+ / 22.12+) |
| npm | 10.9.9 | OK |
| Git | 2.43.0 | OK |
| Chromium + Playwright | pre-installed | Usable for automated end-to-end checks and screenshots |

### 1.3 Dependency verification (actually tested, not assumed)
In a clean Python 3.12 virtual environment, these installed successfully and imported without error:
RDKit 2026.09.3, FastAPI 0.168.1, SQLAlchemy 2.1.10, OpenCV (headless) 5.1.0, Pillow 13.0.0,
NumPy 2.5.5, pandas 3.1.2, Pydantic 2.14.4.

RDKit smoke test: aspirin `CC(=O)Oc1ccccc1C(=O)O` → formula **C9H8O4**, MW **180.159 g/mol**, 2D SVG
depiction rendered. (Matches the accepted literature value of 180.16 g/mol.)

Current npm releases: Vite 8.4, React 19.3, Tailwind CSS 4.3, TypeScript 7.0.
Exact versions will be pinned in Phase 1 (`requirements.txt` with `==`, `package-lock.json`).

---

## 2. Contradictions and gaps in the brief

| # | Issue | Where | Proposed resolution |
|---|---|---|---|
| C1 | The PDF recommends **Streamlit** and says *"do not add React… merely to make the architecture look advanced"*. Your master prompt **requires React + FastAPI**. | PDF §7 vs Prompt Part 2 | The PDF itself allows React + FastAPI "if the rubric requires a separate frontend/backend". Your prompt is the newer instruction, so I propose **React + FastAPI**. Please confirm this is acceptable to your faculty (PDF §18 Q3). |
| C2 | PDF: "SQLite only if persistence is needed". Prompt: SQLAlchemy + SQLite. Neither says *what* is persisted. | PDF §7 vs Prompt Part 4.6 | Persist **analysis history only** (inputs + results). Never store uploaded health images. See D4. |
| C3 | LAB "selected calculations" are **not specified**. | PDF §5, Prompt 5C | I propose a concrete list (§6.3). Needs your approval (D5). |
| C4 | ENGINEER "curated dataset" has **no named source**. MatWeb's terms restrict copying. | PDF §5–6 | Small dataset (~15–20 materials) of *typical* values from standard textbooks/handbooks, each row with a source column and a "typical value, verify before use" label. Needs your approval (D6). |
| C5 | Name clash: the **HEALTH module** and a **system "health-check" endpoint** both want `health.py` / `/api/health`. | Prompt Part 3 | System check becomes `/api/system/status` (file `routes/system.py`); the module keeps `/api/health/...`. |
| C6 | PDF lists Faculty Decisions (§18) that are still open: scope, Chemistry depth, deliverables, data/privacy rules. | PDF §18 | Please tell me any answers you already have; otherwise I'll assume the defaults in §8. |
| C7 | Report export is "optional/if implemented"; format not specified. | PDF §4, Prompt 5B | Recommend **JSON download + print-friendly report page** (browser "Save as PDF") — no extra PDF library. |
| C8 | Prompt's backend tree has no place for pure calculation code separate from orchestration. | Prompt Part 3 | Add `domain/<module>/` for pure, framework-free calculations (§4.2). |

---

## 3. Final architecture

### 3.1 Big picture (beginner explanation)
```
 Browser (React app)                    Python server (FastAPI)
 ┌───────────────────────┐   HTTP/JSON   ┌──────────────────────────────────────┐
 │ Pages & components    │ ───────────▶ │ routes/     ← receives request        │
 │ - collects input      │               │ schemas/    ← validates its shape     │
 │ - shows results       │ ◀─────────── │ services/   ← coordinates the work    │
 │ NO science here       │  ResultEnvelope│ domain/     ← does the science        │
 └───────────────────────┘               │ repositories/ ← talks to DB / CSV     │
                                         └──────────────────────────────────────┘
```
- **Frontend** = what you see. It only collects inputs and displays results.
- **Backend** = where all validation and calculation happens. Because the science lives in plain Python
  functions, it can be tested without starting a browser or a server.
- During development, Vite (the frontend dev server) forwards `/api/*` requests to FastAPI.
  This avoids browser "CORS" problems and keeps setup simple.

### 3.2 Layer rules
| Layer | Folder | May import | Must NOT |
|---|---|---|---|
| Routes | `api/routes/` | schemas, services | contain calculations or DB queries |
| Schemas | `schemas/` | pydantic only | contain logic beyond validation |
| Services | `services/` | domain, repositories, utils | know about HTTP |
| Domain | `domain/` | numpy, rdkit, cv2… | import FastAPI or SQLAlchemy |
| Repositories | `repositories/` | models, db | contain business rules |

---

## 4. Final folder structure

### 4.1 Repository root
```
mediscan/
├── README.md
├── .gitignore
├── .env.example
├── .python-version            # 3.12
├── .nvmrc                     # 22
├── backend/
├── frontend/
├── data/
│   ├── materials.csv          # curated engineering dataset
│   ├── materials_sources.md   # provenance for every row
│   └── samples/               # labelled sample inputs (SMILES list, test images)
└── docs/
    ├── PHASE0_PLAN.md         # this file
    ├── ARCHITECTURE.md
    ├── API.md
    ├── DATABASE.md
    ├── TESTING.md
    ├── LIMITATIONS.md
    ├── PROGRESS.md            # completed / pending / known issues (kept up to date)
    └── screenshots/
```

### 4.2 Backend
```
backend/
├── requirements.txt           # pinned runtime deps
├── requirements-dev.txt       # pytest, httpx, ruff
├── pytest.ini
├── alembic.ini
├── alembic/                   # migrations
└── app/
    ├── main.py                # creates FastAPI app, registers routers & error handlers
    ├── core/
    │   ├── config.py          # settings from environment (.env)
    │   ├── logging.py         # log format; never logs user content
    │   └── errors.py          # maps domain exceptions → friendly JSON errors
    ├── api/routes/
    │   ├── system.py          # /api/system/status
    │   ├── health.py          # HEALTH module
    │   ├── chemistry.py
    │   ├── laboratory.py
    │   ├── engineering.py
    │   └── history.py
    ├── schemas/
    │   ├── common.py          # ResultEnvelope, Metric, ErrorResponse …
    │   ├── health.py  chemistry.py  laboratory.py  engineering.py  history.py
    ├── services/              # one entry point per module, e.g. analyze_chemistry()
    │   ├── health_service.py  chemistry_service.py
    │   ├── laboratory_service.py  engineering_service.py  history_service.py
    ├── domain/                # pure science, no web/db code
    │   ├── exceptions.py      # ValidationFailed, UnsupportedFile, …
    │   ├── chemistry/descriptors.py, lipinski.py, depiction.py
    │   ├── laboratory/calculators.py, conversions.py
    │   ├── engineering/comparison.py
    │   └── health/image_quality.py
    ├── db/
    │   ├── base.py  session.py
    ├── models/analysis_record.py
    ├── repositories/
    │   ├── analysis_repository.py
    │   └── materials_repository.py   # reads data/materials.csv
    └── utils/
        ├── file_validation.py  units.py  reporting.py
└── tests/
    ├── unit/   (test_chemistry.py, test_laboratory.py, test_units.py, test_engineering.py,
    │            test_image_quality.py, test_file_validation.py)
    └── api/    (test_system_api.py, test_chemistry_api.py, …)
```
Deviation from your suggested tree: `core/security.py` → `core/errors.py` (there is no login, so
"security" would be empty; file-safety lives in `utils/file_validation.py`), plus `domain/<module>/`,
`db/` and `history` additions explained above.

### 4.3 Frontend
```
frontend/
├── package.json  package-lock.json  vite.config.ts  tsconfig.json  index.html
├── components.json            # shadcn/ui config
└── src/
    ├── main.tsx
    ├── app/        App.tsx, router.tsx
    ├── layouts/    AppShell.tsx (sidebar/top nav, footer)
    ├── pages/      DashboardPage, HealthPage, ChemistryPage, LaboratoryPage,
    │               EngineeringPage, HistoryPage, NotFoundPage
    ├── components/
    │   ├── ui/     shadcn primitives (button, card, input, tooltip, accordion, toast…)
    │   └── shared/ ModuleHeader, ResultSummary, MetricGrid, WarningsPanel,
    │               AssumptionsPanel, ProvenancePanel, FileDropzone, EmptyState,
    │               ErrorState, LoadingState, Disclaimer
    ├── features/   health/ chemistry/ laboratory/ engineering/  (module-specific forms & views)
    ├── services/   apiClient.ts (one fetch wrapper), chemistryApi.ts …
    ├── hooks/      useAnalysis.ts (loading / error / data state)
    ├── types/      api.ts (mirrors backend ResultEnvelope)
    ├── styles/     globals.css (design tokens)
    └── test/       Vitest + React Testing Library tests
```

---

## 5. Backend design

### 5.1 Shared result format (`ResultEnvelope`)
Every analysis endpoint returns the same shape, so one set of frontend components can render
results from any module.
```json
{
  "status": "success",
  "module": "chemistry",
  "analysis_id": "8f3c…",
  "created_at": "2026-12-15T12:00:00Z",
  "summary": "Aspirin-like molecule: 0 Lipinski violations.",
  "metrics": [
    {"key": "molecular_weight", "label": "Molecular weight", "value": 180.16,
     "unit": "g/mol", "kind": "calculated", "description": "Average MW from RDKit"}
  ],
  "warnings": [],
  "assumptions": ["LogP is the Crippen (Wildman–Crippen 1999) estimate, not a measured value."],
  "limitations": ["Descriptors do not prove efficacy, safety or drug suitability."],
  "provenance": [{"source": "RDKit", "version": "2026.09.3", "kind": "calculated"}],
  "details": { "…module-specific extras, e.g. SVG depiction, step list, chart data…" }
}
```
`kind` distinguishes **measured / calculated / predicted / reference / sample** data (PDF §14).

Errors use one shape too:
```json
{"status": "error", "error": {"code": "INVALID_SMILES", "message": "Could not parse SMILES at position 7.", "field": "smiles"}}
```
HTTP codes: 400 bad input, 413 file too large, 415 unsupported file type, 422 schema mismatch,
500 unexpected (generic message only; full detail goes to the server log, never to the user).

### 5.2 API endpoint plan
| Method | Path | Purpose |
|---|---|---|
| GET | `/api/system/status` | Health-check: app version, DB reachable, RDKit version |
| POST | `/api/chemistry/analyze` | Body `{smiles}` → descriptors, Lipinski, SVG |
| GET | `/api/chemistry/samples` | Labelled sample molecules |
| GET | `/api/laboratory/calculators` | List calculators with formulas, inputs, allowed units |
| POST | `/api/laboratory/calculate/{calculator_id}` | Run one calculation, returns step-by-step |
| POST | `/api/laboratory/convert` | Unit conversion |
| GET | `/api/engineering/properties` | Property list with units |
| GET | `/api/engineering/materials` | List/filter materials (query params) |
| POST | `/api/engineering/compare` | Body `{material_ids, properties}` → table + chart data |
| POST | `/api/health/image-quality` | Multipart image upload → quality metrics |
| GET | `/api/history` · `/api/history/{id}` · DELETE `/api/history/{id}` | Analysis history |

FastAPI auto-generates interactive docs at `/docs`, which will be part of the API documentation.

### 5.3 Database design (SQLite via SQLAlchemy 2, Alembic migrations)
One table is enough for the prototype:

`analysis_records`
| Column | Type | Notes |
|---|---|---|
| id | TEXT (UUID) | primary key |
| module | TEXT | health / chemistry / laboratory / engineering |
| input_summary | JSON | e.g. SMILES string; for HEALTH only filename-free metadata (format, size) |
| result | JSON | the ResultEnvelope |
| app_version | TEXT | reproducibility |
| created_at | DATETIME | UTC |

The materials dataset stays in **CSV** (version-controlled, human-readable, easy to cite) and is read
through `materials_repository.py`. Uploaded images are processed **in memory and never written to disk
or the database**.

### 5.4 Module designs
**CHEM (priority module)**
- Input: SMILES, max 500 chars, trimmed. Parsed with `Chem.MolFromSmiles`; RDKit's parse error is
  captured and turned into a friendly message.
- Metrics: formula, average MW (g/mol), exact mass (Da), Crippen LogP (unitless), HBD, HBA,
  TPSA (Å²), rotatable bonds, ring count, heavy-atom count, formal charge.
- Lipinski Ro5: MW ≤ 500, LogP ≤ 5, HBD ≤ 5, HBA ≤ 10; result lists each rule pass/fail and the
  violation count (≤ 1 violation is conventionally "Ro5-compliant"). RDKit offers two HBD/HBA
  definitions; for the Ro5 check I will use Lipinski's original counts (HBD = number of NH + OH,
  HBA = number of N + O atoms; `CalcNumLipinskiHBD/HBA`) and state this in the result's assumptions.
- Multi-fragment SMILES (salts, e.g. `…​.[Na+]`) → warning; descriptors computed for the whole input
  with the largest fragment noted.
- 2D depiction: RDKit SVG generated on the backend, displayed by the frontend as an image
  (not injected as raw HTML — prevents script injection).
- Tests: aspirin, caffeine, ibuprofen, paracetamol, ethanol, benzene; invalid SMILES; empty;
  too long; charged species. Expected values recorded with their source in the test file.

**LAB** — see §6.3 for the proposed calculator list. Each calculator returns the formula used,
substituted values and each step, with units. Units are handled by a small, explicit
conversion table in `utils/units.py` (no extra library), and every factor is tested.

**ENGINEER** — `materials.csv` columns: id, name, category (metal/polymer/ceramic/composite),
density (g/cm³), Young's modulus (GPa), yield strength (MPa), tensile strength (MPa),
thermal conductivity (W/m·K), melting point (°C), source, notes. Missing values are blank
(shown as "not available", never as 0). Filters: category, numeric ranges. Comparison returns a table
and bar-chart data; one derived metric (specific stiffness E/ρ) with its formula shown.

**HEALTH** — Accept JPEG/PNG only, ≤ 10 MB, ≤ 40 megapixels. Validation checks the actual file
contents (Pillow `verify()` + magic bytes), not just the extension. Metrics: width, height, format,
colour mode, mean brightness (0–255), contrast (std-dev), blur indicator (variance of the Laplacian,
OpenCV), proportion of over/under-exposed pixels. Thresholds are labelled as heuristics.
**No classification model** (no validated dataset — recommended to skip).

### 5.5 Configuration & security
- `.env.example` with `MEDISCAN_ENV`, `DATABASE_URL=sqlite:///./mediscan.db`, `MAX_UPLOAD_MB=10`,
  `LOG_LEVEL`, `CORS_ORIGINS`. No secrets are required by this design (no external APIs).
- `.gitignore` excludes `.env`, `*.db`, `venv/`, `node_modules/`, build output.
- Request size limits, filename never used for storage, no file paths accepted from users.

---

## 6. Frontend design

### 6.1 Design system (tokens in `globals.css`, used through Tailwind)
| Token | Proposed value | Use |
|---|---|---|
| `--background` | `#FAF7F2` warm ivory | page |
| `--surface` | `#FFFFFF` / `#F3EEE6` | cards / subtle panels |
| `--ink` | `#1C2321` deep charcoal | text (contrast ≈ 15:1) |
| `--muted-ink` | `#5B625F` | secondary text (≥ 4.5:1) |
| `--primary` | `#1F6F5F` muted teal-forest | buttons, links, focus ring |
| `--accent` | `#D9822B` warm amber | highlights, badges |
| `--coral` | `#C8553D` | errors / destructive (always paired with icon + text) |
| `--border` | `#E4DDD2` | hairlines |
Per-module accent tint (Health teal, Chem forest, Lab amber, Engineer slate-blue) used **only** for
small identifiers so the app stays cohesive. Typography: Inter (self-hosted via `@fontsource`), scale
12/14/16/18/24/32/44 px, body line-height 1.6, tabular numbers for metric values.

### 6.2 Layout & UX
- **App shell**: compact left sidebar on desktop, collapsible top bar on mobile; footer with disclaimer.
- **Dashboard**: welcome hero with one-sentence mission, four module cards (icon, name, one-line
  purpose, "can / cannot do"), recent analyses (from history), guidance and disclaimers.
- **Module workspace** (identical structure in all four): header + scope note → input panel
  (with "Try a sample") → Analyse button with loading state → result area:
  main finding → metric grid (value + unit + tooltip) → visualisation →
  expandable *Method & formulas*, *Assumptions*, *Sources*, *Limitations*.
- Empty, loading, success, warning and error states for every workflow; toast notifications.
- Accessibility: semantic HTML, labelled inputs, visible focus ring, keyboard-reachable dropzone,
  status never conveyed by colour alone, `prefers-reduced-motion` respected.

### 6.3 Proposed LAB calculators (needs approval — D5)
1. **Solution preparation** — mass = molarity × volume × molar mass
2. **Dilution** — C₁V₁ = C₂V₂ (solve for any one unknown)
3. **Concentration conversion** — mol/L ↔ g/L ↔ mg/mL ↔ % w/v (needs molar mass)
4. **Beer–Lambert law** — A = ε·l·c (solve for any one unknown)
5. **Replicate statistics** — mean, standard deviation, %RSD, % error vs. reference value
6. **Unit converter** — mass, volume, amount, temperature (°C/K/°F), pressure
(Optional later: document/OCR extraction — recommended to defer.)

### 6.4 Frontend dependencies (each justified)
| Package | Why |
|---|---|
| react, react-dom, react-router | UI and page navigation |
| vite, typescript, @vitejs/plugin-react | build tooling (required stack) |
| tailwindcss, @tailwindcss/vite | styling (required stack) |
| shadcn/ui (copies Radix-based components into the repo) + class-variance-authority, clsx, tailwind-merge | accessible components |
| lucide-react | icons |
| recharts | Engineering comparison charts (only chart need) |
| sonner | toast notifications (shadcn default) |
| @fontsource-variable/inter | self-hosted Inter (no Google Fonts call) |
| vitest, @testing-library/react, jsdom | frontend tests |
Not adding: state-management libraries, TanStack Query, Axios — plain `fetch` + one custom hook is
enough and easier to understand. TypeScript will be pinned to whichever major the current Vite/shadcn
templates support cleanly (TypeScript 7 is new; I will fall back to 5.x if any tooling breaks).

---

## 7. Phased implementation checklist
Each phase ends with tests run and `docs/PROGRESS.md` updated. Project stays runnable after every phase.

- [ ] **Phase 0 – Planning** (this document) → *your approval*
- [ ] **Phase 1 – Foundation**: Git repo, folders, venv, pinned deps, `.env.example`, FastAPI app with
      `/api/system/status`, Vite+React+Tailwind+shadcn, Vite proxy, app shell + routes for all pages,
      design tokens. **Exit:** both servers start from README commands; dashboard shows backend status.
- [ ] **Phase 2 – Shared contracts**: ResultEnvelope/Error schemas, exception handlers, logging,
      file validation utils, DB + Alembic + history repository, API client, shared result components,
      loading/error/empty states. **Exit:** a test request flows UI → service → renderer; pytest green.
- [ ] **Phase 3 – CHEM** (vertical slice, Gate C). **Exit:** known molecules match expected values
      within tolerance; invalid SMILES rejected; UI complete.
- [ ] **Phase 4 – LAB**. **Exit:** each formula verified with independent worked examples; edge cases
      (zero, negative, divide-by-zero, missing values).
- [ ] **Phase 5 – ENGINEER**. **Exit:** dataset + provenance documented; filters, comparison, chart;
      missing values handled.
- [ ] **Phase 6 – HEALTH**. **Exit:** file-validation tests (non-image, corrupt, huge, blank, grey/RGB,
      extreme dimensions) pass; no diagnostic language anywhere.
- [ ] **Phase 7 – Integration**: history page, dashboard recent analyses, cross-module error handling,
      Playwright smoke test of all pages.
- [ ] **Phase 8 – Visual polish & accessibility**: spacing, responsive checks at 375/768/1280 px,
      contrast and keyboard review.
- [ ] **Phase 9 – QA**: full test run, clean install from README in a fresh environment, security/privacy review.
- [ ] **Phase 10 – Docs & release**: README, architecture/API/DB/testing docs, limitations,
      screenshots, demo script.

---

## 8. Testing strategy
| Level | Tool | What |
|---|---|---|
| Unit (domain) | pytest | every formula, descriptor, conversion factor, image metric; expected values written **before** trusting output (Gate D) |
| Service | pytest | validation rules, warnings, envelope contents |
| API | pytest + FastAPI TestClient | status codes, error shapes, upload limits, 415/413 cases |
| Frontend | Vitest + Testing Library | shared components render each state; forms show validation feedback |
| End-to-end | Playwright (pre-installed) | each module's happy path + one error path; screenshots |
| Manual | checklist in `docs/TESTING.md` | keyboard-only run, narrow screen, demo rehearsal |
Test data follows the PDF §13 test matrix. Chemistry expected values will cite PubChem computed
properties; your "Chemistry support" teammate should double-check them (PubChem is not reachable from
this container, so I will use well-known published values).

---

## 9. Risk register
| # | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R1 | Work lost when cloud container ends | High | High | Push to GitHub at every milestone (D1) |
| R2 | Faculty rejects React/FastAPI or 4-domain scope | Medium | High | Confirm early (C1/C6); domain logic is framework-free so it could be reused under Streamlit |
| R3 | Scope creep / time pressure | High | High | MVP frozen per module; optional items listed separately |
| R4 | Very new library versions (pandas 3, NumPy 2.5, TS 7, Vite 8) have breaking changes vs. tutorials | Medium | Medium | Pin exact versions; tests after every dependency change |
| R5 | RDKit wheel unavailable on your own computer's Python | Low–Med | High | Use Python 3.12 (verified); document fallback (conda) in README |
| R6 | Inaccurate engineering data | Medium | Medium | Small dataset, per-row source, "typical value" labelling |
| R7 | Misleading health output perceived as diagnosis | Medium | High | Quality metrics only; fixed disclaimers; wording reviewed in QA |
| R8 | Malicious/oversized uploads (decompression bombs) | Low | Medium | Size + pixel limits, content verification, in-memory processing |
| R9 | AI-generated defects | Medium | Medium | Tests per milestone, small diffs, progress log of known issues |
| R10 | Beginner setup difficulty (two servers, two toolchains) | Medium | Medium | Step-by-step README, `.python-version`/`.nvmrc`, single "how to run" section |

---

## 10. Decisions requiring your approval
See the chat summary; the recommended default is listed first for each.
