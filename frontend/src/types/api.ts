// TypeScript mirrors of the backend schemas in backend/app/schemas/common.py.
// Keep these in sync when the backend changes.

export type ModuleId = "health" | "chemistry" | "laboratory" | "engineering";
export type FeatureStatus = "implemented" | "in_progress" | "planned";

export interface SystemStatus {
  status: "ok";
  app: string;
  version: string;
  environment: string;
  python_version: string;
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
