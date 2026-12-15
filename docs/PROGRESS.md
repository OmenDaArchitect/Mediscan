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

## Pending
- Phase 3: CHEM (RDKit). Phase 4: LAB. Phase 5: ENGINEER. Phase 6: HEALTH.
- Phases 7–10: integration, polish, QA, documentation.
