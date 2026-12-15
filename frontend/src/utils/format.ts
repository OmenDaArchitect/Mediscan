// Small display helpers shared by result and history views.
import type { DataKind, Metric } from "../types/api";

/**
 * Human-readable metric value. Numbers keep up to `significantFigures` significant figures
 * (trailing zeros removed), so very small values such as 8.04e-5 are never shown as 0.
 */
export function formatValue(value: Metric["value"], significantFigures = 6): string {
  if (value === null) return "—";
  if (typeof value === "boolean") return value ? "Yes" : "No";
  if (typeof value === "number") {
    if (!Number.isFinite(value)) return "—";
    return Number.isInteger(value) ? String(value) : String(Number(value.toPrecision(significantFigures)));
  }
  return value;
}

/** Local date and time, e.g. "15 Dec 2026, 13:28". Falls back to the raw text if unparsable. */
export function formatDateTime(iso: string): string {
  const date = new Date(iso);
  if (Number.isNaN(date.getTime())) return iso;
  return date.toLocaleString(undefined, { day: "numeric", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });
}

/** Plain-language labels and explanations for where a value comes from. */
export const DATA_KIND_LABELS: Record<DataKind, { label: string; help: string }> = {
  measured: { label: "Measured", help: "Taken directly from your input data." },
  calculated: { label: "Calculated", help: "Computed by a defined formula or algorithm." },
  predicted: { label: "Predicted", help: "An estimate from a model; may differ from experiment." },
  reference: { label: "Reference", help: "Looked up from a cited reference source." },
  sample: { label: "Sample", help: "Illustrative sample data, not a real result." },
};
