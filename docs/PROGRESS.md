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

## Pending
- Phase 4: LAB. Phase 5: ENGINEER. Phase 6: HEALTH.
- Phases 7–10: integration, polish, QA, documentation.
