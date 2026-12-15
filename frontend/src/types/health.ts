// Mirrors the MEDISCAN HEALTH API (backend/app/services/health, backend/app/api/routes/health.py).
import type { ResultEnvelope } from "./api";

export interface HealthLimits {
  formats: string[];
  media_types: string[];
  extensions: string[];
  max_bytes: number;
  max_megapixels: number;
  min_side_px: number;
}

/** "ok" = within the rule-of-thumb range, "check" = worth a look, "info" = neutral remark. */
export type NoteStatus = "ok" | "check" | "info";

export interface QualityNote {
  key: string;
  label: string;
  status: NoteStatus;
  value: string;
  rule: string;
  explanation: string;
}

export type HealthDetails = {
  calculator: "image_quality";
  file: { format: string; width: number; height: number; file_size_bytes: number; mode: string; bit_depth: number; channels: string };
  analysed_size: [number, number];
  histogram: number[]; // percent of pixels per bin, bins spanning 0–255
  histogram_bins: number;
  notes: QualityNote[];
  image_stored: false;
};

export function isHealthResult(result: ResultEnvelope): result is ResultEnvelope<HealthDetails> {
  const details = result.details as Partial<HealthDetails>;
  return result.module === "health" && details.calculator === "image_quality"
    && Array.isArray(details.notes) && Array.isArray(details.histogram);
}
