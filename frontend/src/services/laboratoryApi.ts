import type { CalculatorId, LabResult, UnitCatalogue } from "../types/laboratory";
import { apiGet, apiPost } from "./apiClient";

export const fetchLabUnits = (signal?: AbortSignal) => apiGet<UnitCatalogue>("/api/laboratory/units", signal);

/** Runs one calculator on the server; the result is saved to history. */
export const runLabCalculator = (calculator: CalculatorId, body: Record<string, unknown>) =>
  apiPost<LabResult>(`/api/laboratory/${calculator}`, body);
