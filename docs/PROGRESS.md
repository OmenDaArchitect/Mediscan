# MEDISCAN progress log

## Phase 1 — Foundation (2026-12-15) ✅

### Completed
- Backend (Python 3.12, FastAPI): layered folders, settings via environment variables, logging,
  shared error format with handlers (no stack traces to users), CORS config.
- `GET /api/system/status` and `GET /api/system/modules` (module catalogue is the single source of
  truth for descriptions and feature status).
- Frontend (React + TypeScript + Vite + Tailwind 4): design tokens, Inter font (self-hosted),
  responsive app shell (desktop sidebar, mobile drawer), dashboard, four module pages, 404 page.
- Shared components: Button, Card, Badge, Tooltip, Expandable panel, Loading/Error/Empty states,
  feature-status badge, live API status indicator with re-check.
- Vite dev proxy for `/api` → backend.

### Tested (actually run)
- Backend pytest: 5 passed (status endpoint, module catalogue, scope/disclaimer present,
  no feature falsely marked implemented, 404 error shape).
- Frontend Vitest: 3 passed (cards rendered from API, navigation to module page with "Planned"
  labels, error state with Retry when API unreachable).
- `tsc` type-check and `vite build` succeed.
- Manual browser run (Playwright, Chromium) with both servers running: dashboard loads live data,
  API indicator shows online, sidebar navigation to all four modules, expandable panel toggles,
  unknown route shows 404, mobile (390 px) menu opens/navigates/closes, no console errors.

### Known issues / notes
- `starlette.testclient` prints a deprecation warning about `httpx`; tests still pass. Revisit
  when pinning Phase 2 dependencies.
- shadcn/ui is not installed yet; equivalent small accessible components were written instead.
  Can be adopted in Phase 2 if needed.
- Keyboard-only and screen-reader review not yet done (planned for Phase 8).

## Phase 2 — Shared result format, history, reports, toasts (2026-12-15) ✅

### Completed
- Backend: shared `ResultEnvelope` (metrics with units and data kind, warnings, assumptions,
  limitations, provenance), input validation helpers, SQLite history with Alembic migration,
  history API (list / open / delete one / clear), JSON report download.
- Frontend: `ResultView` (shared result layout, metrics grouped with units and
  "calculated / reference / sample" labels, notes, sources, disclaimer), History page
  (list, open, delete, clear with confirmation), saved-analysis page (`/history/:id`),
  dashboard "Recent analyses" card, toast notifications for delete/clear outcomes,
  print-friendly report (app chrome hidden, white page, cards kept unbroken) via "Print report".
- Module-specific visuals plug into `ResultView` through `features/resultExtras.tsx`.

### Tested (actually run)
- Backend pytest: 28 passed.
- Frontend Vitest: 12 passed (ResultView rendering, JSON link only for saved results,
  dashboard recent analyses + empty state, history list/open/delete/clear/cancel with toasts).
- `tsc -b` and `vite build` succeed.

## Phase 3 — MEDISCAN CHEM (2026-12-15) ✅

### Completed
- Backend: `POST /api/chemistry/analyze` — RDKit SMILES validation with clear error messages
  (`INVALID_SMILES`, HTTP 400), formula, molecular weight, monoisotopic mass, Crippen LogP,
  Lipinski H-bond donors/acceptors, TPSA, rotatable bonds, rings, heavy atoms, Rule of Five
  per-rule results and 2D structure SVG, returned as the shared `ResultEnvelope`.
  Successful analyses are saved to SQLite history; invalid input is not saved.
  `rdkit==2026.9.3` is in `backend/requirements.txt`.
- Frontend: CHEM workspace on the module page (SMILES + optional name, example inputs,
  inline validation errors, toasts), shared `ResultView` with the 2D structure and Lipinski
  table (`features/chemistry/`). The structure SVG is shown as an `<img>` (never injected as
  HTML), so text inside it cannot run as script. Saved chemistry analyses reopen from History
  with the structure. Module catalogue marks all six CHEM features as implemented.

### Tested (actually run)
- Backend pytest: 49 passed, including aspirin (C9H8O4, 180.159 g/mol, HBD 1, HBA 4,
  LogP 1.31), caffeine (C8H10N4O2, 194.194 g/mol, HBD 0, HBA 6) and invalid-input cases.
  Also passes in a fresh virtual environment installed only from `requirements-dev.txt`.
- Frontend Vitest: 15 passed. `tsc -b` and `vite build` succeed.
- Browser (Playwright/Chromium, production build + real backend, 17 checks all passed):
  invalid SMILES (`C1CC`, pentavalent carbon) rejected with clear messages; aspirin and
  caffeine values as above; structure image renders; Lipinski table; success toast; JSON
  report download; print view hides app chrome and form; dashboard recent analyses; open,
  delete and clear history with toasts; mobile (iPhone 13) has no horizontal overflow;
  no unexpected console errors. Screenshots: `docs/screenshots/chemistry-*.png`.

### Known issues / notes
- Example molecules are inputs only; every value shown is calculated by RDKit on the server.

## Phase 4 — MEDISCAN LAB (2026-12-15) ✅

### Completed
- Backend package `app/services/laboratory/` with six independent calculators, each returning the
  shared `ResultEnvelope` with the formula, every substituted step (`details.steps`), inputs
  (labelled "measured"), results, assumptions and limitations; all saved to history:
  - Solution preparation — m = c × V × M, optional purity correction, choice of output mass unit.
  - Dilution — C₁V₁ = C₂V₂, solve for any one value; molar or mass concentrations (not mixed);
    rejects C₂ > C₁; reports diluent volume and dilution factor.
  - Concentration conversion — molarity, molality, g/L, % w/v, % w/w (each defined explicitly).
    Molar mass is required only when moles and grams are mixed (always for molality); solution
    density only between volume- and mass-based quantities. Rejects solute mass ≥ solution mass.
  - Beer–Lambert — A = ε·l·c, solve for any one value; l in cm/mm, c in mol/L…nmol/L;
    warns when A > 1.5.
  - Replicate statistics — mean, sample SD (n − 1), %RSD, SEM, min/max, optional % error;
    %RSD reported as undefined when the mean is zero.
  - Unit converter — mass, volume, amount, length, molar and mass concentration, pressure,
    temperature; exact SI factors; rejects temperatures below absolute zero and negative amounts.
- API: `POST /api/laboratory/{solution-preparation|dilution|concentration-conversion|beer-lambert|
  replicate-statistics|unit-conversion}` and `GET /api/laboratory/units` (unit lists for the UI).
  Invalid input → HTTP 400 `INVALID_INPUT` with the offending `field`; nothing is saved.
- Frontend: LAB workspace (six calculator tabs, "solve for" choices, unit drop-downs from the API,
  inline errors with the field highlighted, toasts), results in the shared `ResultView` with a
  "Formula and calculation steps" panel (`features/laboratory/LabSteps.tsx`), also when reopened
  from History and in print/JSON reports. Module catalogue marks all six LAB features implemented.
- Shared change (bug fix): `formatValue()` now shows 6 significant figures instead of 3 decimal
  places. Before, small results (e.g. 8.04 × 10⁻⁵ mol/L) displayed as "0". CHEM values display
  unchanged (covered by a new test and the CHEM browser regression check).

### Tested (actually run)
- Backend pytest: 114 passed (48 calculator unit tests with hand-worked examples such as
  0.1 M NaCl in 250 mL = 1.461 g, 37 % w/w HCl at 1.19 g/mL = 12.0762 mol/L, 0.9 % saline =
  0.154 mol/L, NADH ε₃₄₀ = 6220 → A = 0.622, 1 atm = 760 mmHg, −40 °C = −40 °F, round trips and
  invalid input; 14 API tests incl. history saving and JSON report).
- Frontend Vitest: 29 passed (LAB request bodies for all six calculators, solve-for, inputs
  shown only when needed, client and server validation, toasts, number formatting).
- `tsc -b` and `vite build` succeed.
- Browser (Playwright/Chromium, production build + real backend, 21 checks all passed): all six
  calculators with the known values above, invalid input rejected and highlighted, formula and
  steps shown, print view, JSON report, exactly six LAB history entries (invalid ones not saved),
  saved result reopens with steps, CHEM aspirin regression, iPhone 13 layout with every control
  inside the screen, no unexpected console errors. Screenshots: `docs/screenshots/laboratory-*.png`.

### Known issues / notes
- Number inputs use the browser's number field; decimal separator is a dot.
- Step text uses compact scientific notation for very small/large numbers (e.g. 8.03859e-05).

## Phase 5 — MEDISCAN ENGINEER (2026-12-15) ✅ calculators · ⏳ material data awaiting verification

### Completed
- Shared refactor (separate commit, behaviour unchanged): unit machinery and result helpers moved to
  `app/services/calculators/` (`units.py`, `common.py`); form components to
  `frontend/src/components/form/fields.tsx`; steps panel to `components/shared/CalculationSteps.tsx`.
  LAB imports still work (re-exports); LAB unit catalogue verified identical.
- Backend package `app/services/engineering/`. Every result shows its formula and substituted steps,
  labels inputs "measured" and outputs "calculated", and carries the limitation "Educational
  calculation only. It is not a structural safety assessment, design check, certification or
  engineering approval." No result makes a safety verdict (tested).
  - Unit converter — 17 categories (force, stress, energy, power, torque, length, area, volume, mass,
    time, velocity, acceleration, angular velocity, density, temperature, temperature difference,
    expansion coefficient), SI and US customary units from exact definitions (lbf = lb × g₀, etc.).
  - Stress and strain — σ = F/A (solid round, rectangle, tube or known area; sign gives
    tension/compression), ε = ΔL/L₀, Hooke's law (solve for σ, ε or E), axial elongation
    ΔL = F·L₀/(A·E). Warns when |ε| > 0.5 % (linear-elastic assumption doubtful).
  - Force and motion — F = m·a (solve for any one), weight W = m·g₀, constant-acceleration motion
    from (u, a, t), (u, v, a) or (u, v, t).
  - Work, energy, power, torque — W = F·d·cos θ, KE, PE, P = W/t, P = F·v, τ = F·r·sin θ, P = τ·ω.
  - Thermal expansion — ΔL = α·L₀·ΔT, ΔV ≈ 3α·V₀·ΔT, α from a measurement; ΔT as a difference
    or two temperatures (not below 0 K); rejects implausible α (|α| > 10⁻³ /K).
- Material data infrastructure (decision D1, staged): `app/data/materials/` holds three CSV files —
  sources, materials, and one row per property value with unit, basis, temperature, source id and
  table/page — and a README with the rules. `app/repositories/materials_repository.py` refuses the
  whole catalogue if any value lacks a source, table/page, basis or temperature, uses the wrong
  unit, or is outside a plausibility range. **The files are shipped empty: no material values have
  been entered.** Comparison (2–6 materials; values labelled "reference" with per-value source;
  specific stiffness E/ρ and specific strength σy/ρ labelled "calculated"; warnings for mixed
  bases/temperatures and missing values) is tested only with fictitious test data in temporary
  folders.
- API: `GET /api/engineering/units`, `POST /api/engineering/{unit-conversion|stress-strain|
  force-motion|work-power-torque|thermal-expansion}`, `GET /api/engineering/materials/status`,
  `GET /api/engineering/materials` (category/search filters), `POST /api/engineering/materials/compare`.
  Successful results saved to history; invalid input → 400 and not saved.
- Frontend: ENGINEER workspace (five calculator tabs + Materials), shared form fields, educational
  disclaimer, toasts, steps panel (also when reopened from History and in print/JSON reports).
  Materials tab shows "Awaiting verified data" while the catalogue is empty; with data it offers
  filters, a 2–6 selection, a side-by-side table (basis, temperature, source and table/page per
  value) and a plain-SVG bar chart (no chart library).
- Module catalogue: six ENGINEER features "implemented"; "Verified material dataset" stays "planned".

### Tested (actually run)
- Backend pytest: 247 passed (43 unit-converter, 51 calculator, 24 material-catalogue, 14
  engineering API tests, plus all earlier CHEM/LAB tests). Hand-worked examples include 10 kN on
  Ø10 mm = 127.324 MPa, 250 MPa / 0.00125 = 200 GPa, braking from 100 km/h at 5 m/s² = 5.55556 s
  and 77.1605 m, 15 N·m at 3000 rpm = 4712.39 W, 1 m with α = 12 × 10⁻⁶/K over 50 K =
  0.6 mm, 1 ksi = 6.89476 MPa.
- Frontend Vitest: 37 passed (8 new ENGINEER tests: request bodies, solve-for nulls, two-temperature
  input, server error highlighting, awaiting-data state, comparison table and chart).
- `tsc -b` and `vite build` succeed.
- Browser (Playwright/Chromium, production build + real backend): ENGINEER 23/23 checks passed
  (all calculators with the values above, invalid input rejected and highlighted, print view, JSON
  report, history, awaiting-data materials tab, iPhone 13 layout with every control inside the
  screen, no unexpected console errors). Regression: CHEM 17/17 and LAB 21/21 passed.
  Screenshots: `docs/screenshots/engineering-*.png`.

### Known issues / notes
- **No material values are populated.** The public sources (MIL-HDBK-5J, NIST) could not be
  downloaded from the build environment. To populate, add rows from the cited tables following
  `backend/app/data/materials/README.md`; the "Verified material dataset" feature should be marked
  implemented only after that review.
- The material comparison chart has been tested in jsdom with fictitious data only; it has not been
  seen in a real browser with real data yet.
- Per decision D3, calculated stress is not compared with yield strength.

## Phase 6 — MEDISCAN HEALTH (2026-12-15) ✅

### Completed
- Shared groundwork (no change for other modules): `app/core/uploads.read_limited_body` reads the
  raw request body in memory with a hard limit (413 before or while reading, 400 when empty); no
  multipart parsing, so nothing is spooled to a temporary file. `max_image_megapixels` setting;
  Pillow and NumPy pinned explicitly; frontend `apiPostBinary` sends a File as the raw body.
- Backend package `app/services/health/`:
  - `file_validation` — JPEG/PNG decided from the contents (first bytes + Pillow), never from name,
    extension or declared type (a mismatch is noted). Size checked from the header before decoding:
    ≤ 40 megapixels, both sides ≥ 32 px; multi-frame images refused; damaged/truncated files refused.
    GIF, TIFF, BMP, WebP, DICOM, PDF and SVG get 415 with what the file appears to be.
  - `image_loading` — decode once in memory; copy for statistics ≤ 2048 px (JPEG reduced-size
    decoding, box averaging); 16-bit scaled to 0–255; colour → BT.601 luma; transparency reported;
    EXIF not read.
  - `image_quality` (NumPy) — mean brightness, RMS contrast, 1st–99th percentile range,
    near-black/near-white %, sharpness index (Laplacian variance on a copy ≤ 1024 px), histogram
    entropy, 64-bin histogram.
  - `analysis` — shared `ResultEnvelope`; file properties labelled "measured", indicators
    "calculated"; neutral rule-of-thumb notes (ok / check / info) each with its threshold; blank
    images refused; fixed disclaimer ("not a diagnosis, not clinical-grade, thresholds not
    validated for medical images").
- API: `GET /api/health/limits`, `POST /api/health/image-quality` (raw body). Successful analyses
  saved to history with `input_summary` = format, byte size, width, height only. Invalid uploads
  (415/413/400) are not saved.
- Frontend: HEALTH workspace (disclaimer, privacy notice, drag-and-drop/keyboard file chooser with
  browser pre-check, temporary preview, inline errors, toasts), quality notes (status as text +
  icon), plain-SVG brightness histogram with a table view, "image not stored" notice; the same
  extras appear when a result is reopened from History. Preview object URLs are revoked when the
  file changes, is removed or the workspace is left; previews are hidden in print.
- Module catalogue: all three HEALTH features "implemented". README updated (status, API, HEALTH
  privacy and limits).

### Tested (actually run)
- Backend pytest: 314 passed (67 new: 4 upload-reader, 20 file-validation, 29 image-quality, 14
  HEALTH API). Hand-worked values: half-black/half-white 100 × 100 image → mean 127.5, contrast
  127.5, 50 % near black and near white, entropy 1 bit, sharpness 255² × 2 / 98 = 1327.04;
  0…255 ramp → entropy 8 bits, contrast √((256² − 1)/12), sharpness 0; 16-bit ramp gives the same
  values; red/blue image → BT.601 luma mean. Validation cases: non-image, GIF/TIFF/BMP/WebP/DICOM/
  PDF, truncated PNG/JPEG, 48-megapixel "bomb" (tiny file), < 32 px, blank, animated PNG, empty
  body, > 10 MB. Privacy tests: file name sent in a header is not stored; EXIF camera model and GPS
  not in any result; a guard fails the test on any Python file write or temporary file during an
  analysis; a wording scan finds no diagnostic terms.
- Frontend Vitest: 47 passed (8 new HEALTH tests incl. raw-bytes upload without file name, preview
  URL revoked on change/remove/unmount, browser pre-check, server errors, History view;
  2 new apiClient tests). `tsc -b` and `vite build` succeed.
- Browser (Playwright/Chromium, production build + real backend, synthetic test images only):
  HEALTH 23/23 checks passed — preview, upload headers, result, print view, JSON report without
  file name or image data, preview URL revoked on change/remove/leaving the page, dark and blurred
  notes, renamed GIF and truncated PNG refused, 11 MB refused in the browser, exactly four history
  entries with no file names/EXIF/GPS, History reopen without preview, iPhone 13 layout. After the
  run no image file existed on disk and the history database contained no PNG/JPEG signatures or
  file names. Regression: CHEM 17/17, LAB 21/21, ENGINEER 23/23 passed.
  Screenshots: `docs/screenshots/health-*.png` (synthetic test pattern).

### Known issues / notes
- The quality thresholds are general rules of thumb, not validated for any medical image type;
  dark backgrounds common in some images trigger the near-black note by design of the rule.
- The no-disk test guards Python-level writes; native libraries (Pillow decoders) are not
  instrumented, though Pillow decodes from memory here.
- No rate limiting on the upload endpoint (no module has it); to be reviewed in Phase 9 QA.
- Not tested: CMYK JPEG, 12-bit JPEG and 16-bit colour PNG. The code converts CMYK to RGB and relies
  on Pillow for the others (Pillow reduces 16-bit colour PNG to 8-bit; the bit depth is still
  reported from the PNG header).
- The browser preview shows the file name on screen only; it is never sent to the server.

## Phase 7 — Integration & QA audit (2026-12-15) ✅ audit · ⏳ deployment configuration (Phase 8)

### Completed
- Verified all four modules on main: 24 `/api` routes in the OpenAPI schema, four frontend workspaces
  and result-extra views registered, one Alembic migration (`0001`, table `analysis_records`).
- Fixed two confirmed defects (separate commits):
  - Dashboard overflowed horizontally on phones (436 px page at 375 px) when a long history title,
    such as a HEALTH result, appeared in "Recent analyses". The card now shrinks and truncates.
  - RDKit printed rejected SMILES to the server's stderr, and sanitising messages reached Python
    logging, contrary to the "never log user-submitted content" rule. Parsing now captures RDKit's
    messages with `rdBase.CaptureErrorLog()`; user-facing error text is unchanged.

### Tested (actually run)
- Backend pytest: 315 passed (1 new log-privacy test). Frontend Vitest: 47 passed. `tsc -b` and
  `vite build` succeed.
- Browser (Playwright/Chromium, production build + real backend): cross-module integration
  31/31 — dashboard and navigation, one analysis per module, one shared result schema, history
  save/reopen with each module's own view, JSON reports, print-to-PDF (title + disclaimer, no app
  chrome), not-found and malformed-id errors, invalid input in every module (shared error shape,
  nothing saved), backend-down retry, layouts at 375/768/1280 px, mobile menu, delete.
  Regression: CHEM 17/17, LAB 21/21, ENGINEER 23/23, HEALTH 23/23.
- Privacy: history database contained no file names, EXIF/GPS text or PNG/JPEG data; backend log
  contained only request lines. Upload limits checked on the live server (11 MB declared and
  chunked → 413, empty → 400); CORS preflight from an unlisted origin refused. No secrets, `.env`
  or database files anywhere in git history.

### Known issues / notes (for Phase 8)
- A production frontend host must route `/api` to the backend and serve `index.html` for app
  routes; Vite's proxy only works in `dev`/`preview`. The API client has no configurable base URL.
- SQLite needs a persistent disk and an absolute `MEDISCAN_DATABASE_URL` (not in `.env.example`).
  Run one backend process: migrations run at startup.
- `/docs` and `/api/system/status` (environment, Python version) are public; no rate limiting;
  no CI; history page shows at most 100 entries.

## Phase 8 — Deployment configuration (2026-12-15) ✅ configuration · ⏳ not deployed

### Completed
- **Per-browser history (decision D1, option C).** The server issues a random identifier cookie
  (`secrets.token_urlsafe(32)`, HttpOnly, SameSite=Lax, Secure in production, path `/api`); records
  store only its SHA-256 hash (migration `0002`, column `owner_hash`). Listing, reopening, report
  download, single delete and delete-all are limited to the caller's records; another browser's
  record answers 404. Records saved before `0002` have no owner and are hidden. The UI states that
  this is browser-level separation, not a login or a secure place for sensitive data.
- **Single origin.** With `MEDISCAN_FRONTEND_DIST`, FastAPI serves the built app: hashed assets
  cached for a year, `index.html` with no-cache for every non-API page (deep links and refresh work),
  JSON 404 kept for unknown `/api` paths, nothing outside the build folder reachable.
- **Production settings and start-up checks.** Production refuses to start, listing each problem,
  with a relative or in-memory SQLite path, a missing or read-only database folder, a missing build,
  an invalid log level or a limit below 1.
- **Exposure.** `/docs`, `/redoc`, `/openapi.json` off in production unless `MEDISCAN_API_DOCS=true`;
  `/api/system/status` omits environment and Python version in production.
- **Readiness.** `GET /api/system/ready`: 200 when the history database answers, 503 `NOT_READY` otherwise.
- **HEALTH upload limits (D3).** 20 uploads per minute per client IP and at most 2 analyses at once;
  429 `RATE_LIMITED` with `Retry-After`, nothing saved. Other modules unaffected.
- **Container (D2, D5).** Multi-stage `Dockerfile` (Node 22 build, Python 3.12 runtime, non-root user,
  HEALTHCHECK on `/ready`), `deploy/start.sh` (one uvicorn worker, proxy headers), `compose.yaml`
  (local rehearsal with a named volume), `render.yaml` (one instance, 1 GB disk at `/data`, health
  check, production variables, auto-deploy off). README "Deployment" and `.env.example` rewritten.

### Tested (actually run)
- Backend pytest: 359 passed (44 new: isolation, migration upgrade, start-up checks, production mode,
  frontend serving incl. path traversal, rate limits incl. concurrent uploads). Frontend Vitest: 48
  passed. `tsc -b` and `vite build` succeed.
- Docker image built locally (522 MB) and run with a named volume: container healthy, runs as a
  non-root user, migrations 0001→0002 applied on the volume, `/docs`/`/redoc`/`/openapi.json` not served.
- Browser (Playwright/Chromium) against the container on one origin: CHEM 17/17, LAB 21/21,
  ENGINEER 23/23, HEALTH 23/23, cross-module integration 31/31, Phase 8 checks 16/16 (deep links and
  reloads for all modules and `/history/:id`, cookie flags, two separate browser sessions isolated
  for list/reopen/report/delete/clear, 21st upload → 429 shown in the HEALTH workspace).
- Persistence: browser A's history survived `docker restart` and a removed-and-recreated container
  on the same volume; a new browser still saw nothing. A relative database URL stopped start-up with
  the documented message. The volume's database held no file names, image data or cookie values.

### Known issues / notes
- Not deployed. `render.yaml` field names could not be re-checked against Render's documentation
  from the development environment (render.com unreachable); verify when creating the Blueprint.
- Browser-level isolation only: no accounts; clearing cookies loses access; orphaned records remain
  in the database (no automatic clean-up or retention period yet).
- Limits are per process and in memory: correct only with one instance and one worker; they reset
  on restart. `FORWARDED_ALLOW_IPS` defaults to `*` because the container is only reachable through
  the platform proxy.
- Local Docker builds in this development sandbox needed its proxy certificate added in a scratch
  copy of the Dockerfile; the committed Dockerfile is unchanged and needs nothing extra elsewhere.
- No CI; no automated backups (documented manual backup).

## Pending
- Phase 5 follow-up: populate verified material data (see Phase 5).
- Phase 8 deployment to Render after approval. Phases 9–10: polish, QA, documentation.
