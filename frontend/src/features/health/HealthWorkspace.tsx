// MEDISCAN HEALTH workspace: choose one JPEG/PNG image, get technical image-quality indicators.
// The chosen file stays in this component's memory only and is dropped when it changes,
// is removed, or the page is left. Only the bytes are sent (never the file name).
import { AlertTriangle, Loader2, ScanSearch, ShieldCheck } from "lucide-react";
import { useState } from "react";
import { ResultView } from "../../components/shared/ResultView";
import { ErrorState, LoadingState } from "../../components/shared/States";
import { useToast } from "../../components/shared/Toast";
import { Button } from "../../components/ui/Button";
import { useApiResource } from "../../hooks/useApiResource";
import { ApiError } from "../../services/apiClient";
import { analyseImage, fetchHealthLimits } from "../../services/healthApi";
import type { ResultEnvelope } from "../../types/api";
import { HealthExtras } from "./HealthExtras";
import { ImageDropzone, precheckFile } from "./ImageDropzone";
import { LocalPreview } from "./LocalPreview";

const INPUT_ERRORS = ["INVALID_INPUT", "VALIDATION_ERROR", "UNSUPPORTED_MEDIA_TYPE", "PAYLOAD_TOO_LARGE"];

export function HealthWorkspace() {
  const limits = useApiResource(fetchHealthLimits);
  const [file, setFile] = useState<File | null>(null);
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ResultEnvelope | null>(null);
  const { notify } = useToast();

  function choose(next: File) {
    setResult(null);
    const problem = limits.data ? precheckFile(next, limits.data) : null;
    setError(problem);
    setFile(problem ? null : next);
  }

  function clear() {
    setFile(null);
    setResult(null);
    setError(null);
  }

  async function run() {
    if (!file) return;
    setRunning(true);
    setError(null);
    try {
      setResult(await analyseImage(file));
      notify("success", "Analysis complete", "Results saved to history; the image was not stored.");
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : "The analysis failed.";
      setError(message);
      setResult(null);
      // Problems with the file are shown beside the chooser; server or network problems also get a toast.
      if (!(cause instanceof ApiError && INPUT_ERRORS.includes(cause.code))) notify("error", "Analysis failed", message);
    } finally {
      setRunning(false);
    }
  }

  if (limits.loading && !limits.data) return <LoadingState label="Loading image limits…" rows={2} />;
  if (limits.error || !limits.data)
    return <ErrorState title="Could not load the image checker" message={limits.error?.message ?? "Unknown error"} onRetry={limits.reload} />;

  return (
    <div className="space-y-8">
      <div className="space-y-4 print:hidden">
        <p className="rounded-xl bg-amber-soft/60 px-4 py-3 text-sm text-[#8a4f12] ring-1 ring-amber/30">
          Educational image-quality check only. MEDISCAN HEALTH does not diagnose, detect disease or interpret what an
          image shows, and its results are not clinical-grade.
        </p>
        <p className="flex items-start gap-2 text-sm text-ink-muted">
          <ShieldCheck className="mt-0.5 size-4 shrink-0 text-teal" aria-hidden />
          The image is analysed in memory on the MEDISCAN server and is not stored. Its file name and embedded metadata
          (such as EXIF location) are not saved. History keeps only the results and the image's format, size and dimensions.
        </p>
        <ImageDropzone limits={limits.data} file={file} onChoose={choose} onClear={clear} disabled={running} />
        {file && <LocalPreview file={file} />}
        {error && (
          <p role="alert" className="flex items-start gap-2 rounded-xl bg-coral-soft/70 px-4 py-3 text-sm text-coral ring-1 ring-coral/20">
            <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden />
            {error}
          </p>
        )}
        <div className="flex justify-end">
          <Button type="button" onClick={run} disabled={!file || running}>
            {running ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <ScanSearch className="size-4" aria-hidden />}
            {running ? "Analysing…" : "Analyse image quality"}
          </Button>
        </div>
      </div>

      {result && (
        <div className="border-t border-line pt-8 print:border-0 print:pt-0">
          <ResultView result={result}>
            <HealthExtras result={result} />
          </ResultView>
        </div>
      )}
    </div>
  );
}
