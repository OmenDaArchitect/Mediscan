// HEALTH visuals inside ResultView (workspace and History): quality notes, histogram and a
// reminder that the image itself was not stored.
import { ShieldCheck } from "lucide-react";
import type { ResultEnvelope } from "../../types/api";
import { isHealthResult } from "../../types/health";
import { HistogramChart } from "./HistogramChart";
import { QualityNotes } from "./QualityNotes";

export function HealthExtras({ result }: { result: ResultEnvelope }) {
  if (!isHealthResult(result)) return null;
  const { notes, histogram, analysed_size, file } = result.details;
  return (
    <>
      <QualityNotes notes={notes} />
      <HistogramChart histogram={histogram} />
      <p className="flex items-start gap-2 rounded-xl bg-teal-soft/60 px-4 py-3 text-sm text-forest ring-1 ring-teal/20" data-testid="image-not-stored">
        <ShieldCheck className="mt-0.5 size-4 shrink-0" aria-hidden />
        <span>
          Image not stored: only these results and the file's format, size and dimensions
          ({file.width} × {file.height} {file.format}) are kept. Statistics were measured at {analysed_size[0]} × {analysed_size[1]} px.
        </span>
      </p>
    </>
  );
}
