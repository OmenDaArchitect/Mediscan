// Lists saved analyses with delete and clear-all actions.
import { History, Trash2 } from "lucide-react";
import { useCallback, useState } from "react";
import { EmptyState, ErrorState, LoadingState } from "../components/shared/States";
import { HistoryList } from "../components/shared/HistoryList";
import { useToast } from "../components/shared/Toast";
import { Button } from "../components/ui/Button";
import { useApiResource } from "../hooks/useApiResource";
import { clearHistory, deleteAnalysis, fetchHistory } from "../services/historyApi";
import type { HistoryItem } from "../types/api";

const PAGE_SIZE = 100;

export function HistoryPage() {
  const load = useCallback((signal: AbortSignal) => fetchHistory({ limit: PAGE_SIZE }, signal), []);
  const history = useApiResource(load);
  const { notify } = useToast();
  const [busy, setBusy] = useState(false);

  async function handleDelete(item: HistoryItem) {
    if (busy) return;
    if (!window.confirm(`Delete the analysis "${item.title}"? This cannot be undone.`)) return;
    setBusy(true);
    try {
      await deleteAnalysis(item.id);
      notify("success", "Analysis deleted", item.title);
      history.reload();
    } catch (error) {
      notify("error", "Could not delete analysis", error instanceof Error ? error.message : undefined);
    } finally {
      setBusy(false);
    }
  }

  async function handleClear() {
    if (!window.confirm("Delete all analyses saved in this browser? This cannot be undone.")) return;
    setBusy(true);
    try {
      const { deleted } = await clearHistory();
      notify("success", "History cleared", `${deleted} ${deleted === 1 ? "analysis" : "analyses"} deleted.`);
      history.reload();
    } catch (error) {
      notify("error", "Could not clear history", error instanceof Error ? error.message : undefined);
    } finally {
      setBusy(false);
    }
  }

  const items = history.data?.items ?? [];
  const total = history.data?.total ?? 0;

  return (
    <div className="space-y-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-semibold uppercase tracking-[0.16em] text-teal">This browser only</p>
          <h1 className="mt-1 text-3xl font-extrabold tracking-tight sm:text-4xl">Analysis history</h1>
          <p className="mt-2 max-w-2xl text-ink-muted">
            Every completed analysis is saved and linked to this browser, so other visitors cannot see it.
            Open one to view or print its report, or delete entries you no longer need.
          </p>
          <p className="mt-2 max-w-2xl text-sm text-ink-subtle">
            This is browser-level separation, not an account or login: anyone using this browser profile
            can see this history, and clearing cookies removes access to it. Do not enter personal or
            sensitive medical information.
          </p>
        </div>
        {items.length > 0 && (
          <Button variant="secondary" onClick={handleClear} disabled={busy}>
            <Trash2 className="size-4" aria-hidden /> Clear history
          </Button>
        )}
      </header>

      {history.loading && !history.data && <LoadingState label="Loading history…" rows={3} />}
      {history.error && <ErrorState title="Could not load history" message={history.error.message} onRetry={history.reload} />}
      {history.data && items.length === 0 && (
        <EmptyState icon={<History className="size-6" aria-hidden />} title="No saved analyses">
          Run an analysis in a module and it will appear here.
        </EmptyState>
      )}
      {items.length > 0 && (
        <section aria-label="Saved analyses" className="space-y-2">
          <p className="text-sm text-ink-muted">
            Showing {items.length} of {total} {total === 1 ? "analysis" : "analyses"}, newest first.
          </p>
          <HistoryList items={items} onDelete={handleDelete} />
        </section>
      )}
    </div>
  );
}
