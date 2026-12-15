// Dashboard card listing the five most recent saved analyses.
import { ArrowRight, History } from "lucide-react";
import { Link } from "react-router";
import { useApiResource } from "../../hooks/useApiResource";
import { fetchHistory } from "../../services/historyApi";
import { Card } from "../ui/Card";
import { HistoryList } from "./HistoryList";
import { EmptyState, ErrorState, LoadingState } from "./States";

const RECENT_COUNT = 5;
const loadRecent = (signal: AbortSignal) => fetchHistory({ limit: RECENT_COUNT }, signal);

export function RecentAnalyses() {
  const recent = useApiResource(loadRecent);
  const total = recent.data?.total ?? 0;

  return (
    // min-w-0 lets this grid item shrink so long titles truncate instead of widening the page on phones.
    <Card className="min-w-0 p-6">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h2 id="recent-heading" className="text-lg font-bold tracking-tight">Recent analyses</h2>
          <p className="mt-1 text-sm text-ink-muted">Saved for this browser only. Uploaded images are never stored.</p>
        </div>
        {total > 0 && (
          <Link to="/history" className="inline-flex shrink-0 items-center gap-1 text-sm font-semibold text-forest hover:underline">
            View all ({total}) <ArrowRight className="size-4" aria-hidden />
          </Link>
        )}
      </div>
      <div className="mt-5">
        {recent.loading && !recent.data && <LoadingState label="Loading recent analyses…" rows={2} />}
        {recent.error && <ErrorState title="Could not load history" message={recent.error.message} onRetry={recent.reload} />}
        {recent.data && recent.data.items.length === 0 && (
          <EmptyState icon={<History className="size-6" aria-hidden />} title="No analyses yet">
            Run an analysis in a module and it will appear here.
          </EmptyState>
        )}
        {recent.data && recent.data.items.length > 0 && <HistoryList items={recent.data.items} compact />}
      </div>
    </Card>
  );
}
