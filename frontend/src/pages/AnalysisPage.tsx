// Opens one saved analysis from history and shows its full report.
import { ArrowLeft, Trash2 } from "lucide-react";
import { useCallback, useState } from "react";
import { Link, useNavigate, useParams } from "react-router";
import { ResultView } from "../components/shared/ResultView";
import { ErrorState, LoadingState } from "../components/shared/States";
import { useToast } from "../components/shared/Toast";
import { Button } from "../components/ui/Button";
import { RESULT_EXTRAS } from "../features/resultExtras";
import { useApiResource } from "../hooks/useApiResource";
import { deleteAnalysis, fetchAnalysis } from "../services/historyApi";

export function AnalysisPage() {
  const { analysisId = "" } = useParams();
  const load = useCallback((signal: AbortSignal) => fetchAnalysis(analysisId, signal), [analysisId]);
  const analysis = useApiResource(load);
  const navigate = useNavigate();
  const { notify } = useToast();
  const [deleting, setDeleting] = useState(false);

  async function handleDelete() {
    if (!analysis.data || !window.confirm(`Delete the analysis "${analysis.data.title}"? This cannot be undone.`)) return;
    setDeleting(true);
    try {
      await deleteAnalysis(analysisId);
      notify("success", "Analysis deleted", analysis.data.title);
      navigate("/history");
    } catch (error) {
      notify("error", "Could not delete analysis", error instanceof Error ? error.message : undefined);
      setDeleting(false);
    }
  }

  const Extra = analysis.data ? RESULT_EXTRAS[analysis.data.module] : undefined;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3 print:hidden">
        <Link to="/history" className="inline-flex items-center gap-1.5 rounded-lg text-sm font-medium text-ink-muted hover:text-ink">
          <ArrowLeft className="size-4" aria-hidden /> History
        </Link>
        {analysis.data && (
          <Button variant="ghost" onClick={handleDelete} disabled={deleting}>
            <Trash2 className="size-4" aria-hidden /> Delete
          </Button>
        )}
      </div>
      {analysis.loading && <LoadingState label="Loading analysis…" rows={3} />}
      {analysis.error && <ErrorState title="Could not open this analysis" message={analysis.error.message} onRetry={analysis.reload} />}
      {analysis.data && (
        <ResultView result={analysis.data}>{Extra && <Extra result={analysis.data} />}</ResultView>
      )}
    </div>
  );
}
