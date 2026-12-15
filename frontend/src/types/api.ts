// TypeScript mirrors of the backend schemas in backend/app/schemas/common.py.
// Keep these in sync when the backend changes.

export type ModuleId = "health" | "chemistry" | "laboratory" | "engineering";
export type FeatureStatus = "implemented" | "in_progress" | "planned";

export interface SystemStatus {
  status: "ok";
  app: string;
  version: string;
  /** Omitted by the server in production. */
  environment?: string;
  /** Omitted by the server in production. */
  python_version?: string;
  server_time: string;
}

export interface ModuleFeature {
  name: string;
  description: string;
  status: FeatureStatus;
}

export interface ModuleInfo {
  id: ModuleId;
  name: string;
  tagline: string;
  description: string;
  input_types: string[];
  can_do: string[];
  cannot_do: string[];
  features: ModuleFeature[];
  planned_phase: number;
  disclaimer: string;
}

export interface ApiErrorBody {
  status: "error";
  error: { code: string; message: string; field?: string | null };
}

// ---- Shared analysis result format (mirrors ResultEnvelope in backend/app/schemas/common.py)
export type DataKind = "measured" | "calculated" | "predicted" | "reference" | "sample";

export interface Metric {
  key: string;
  label: string;
  value: number | string | boolean | null;
  unit: string | null;
  kind: DataKind;
  description: string | null;
  group: string | null;
}

export interface Provenance {
  source: string;
  detail: string | null;
  version: string | null;
  kind: DataKind;
  url: string | null;
}

export interface ResultEnvelope<TDetails = Record<string, unknown>> {
  status: "success";
  module: ModuleId;
  analysis_id: string | null;
  created_at: string;
  title: string;
  summary: string;
  metrics: Metric[];
  warnings: string[];
  assumptions: string[];
  limitations: string[];
  provenance: Provenance[];
  details: TDetails;
}

export interface HistoryItem {
  id: string;
  module: ModuleId;
  title: string;
  summary: string;
  input_summary: Record<string, unknown>;
  created_at: string;
}

export interface HistoryList {
  items: HistoryItem[];
  total: number;
}
