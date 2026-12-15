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

## Pending
- Phase 5: ENGINEER. Phase 6: HEALTH.
- Phases 7–10: integration, polish, QA, documentation.
