import type { ResultEnvelope } from "../types/api";
import type { EngCalculatorId, EngUnitCatalogue, Material, MaterialsStatus } from "../types/engineering";
import { apiGet, apiPost } from "./apiClient";

export const fetchEngUnits = (signal?: AbortSignal) => apiGet<EngUnitCatalogue>("/api/engineering/units", signal);

/** Runs one calculator on the server; the result is saved to history. */
export const runEngCalculator = (calculator: EngCalculatorId, body: Record<string, unknown>) =>
  apiPost<ResultEnvelope>(`/api/engineering/${calculator}`, body);

export const fetchMaterialsStatus = (signal?: AbortSignal) =>
  apiGet<MaterialsStatus>("/api/engineering/materials/status", signal);

export const fetchMaterials = (signal?: AbortSignal) => apiGet<Material[]>("/api/engineering/materials", signal);

/** Compares 2–6 materials; the result is saved to history. */
export const compareMaterials = (materialIds: string[], properties: string[] | null) =>
  apiPost<ResultEnvelope>("/api/engineering/materials/compare", { material_ids: materialIds, properties });
