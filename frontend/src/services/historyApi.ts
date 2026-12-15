import type { HistoryList, ModuleId, ResultEnvelope } from "../types/api";
import { apiDelete, apiGet } from "./apiClient";

export function fetchHistory(params: { module?: ModuleId; limit?: number } = {}, signal?: AbortSignal) {
  const query = new URLSearchParams({ limit: String(params.limit ?? 20) });
  if (params.module) query.set("module", params.module);
  return apiGet<HistoryList>(`/api/history?${query}`, signal);
}

export const fetchAnalysis = (id: string, signal?: AbortSignal) =>
  apiGet<ResultEnvelope>(`/api/history/${encodeURIComponent(id)}`, signal);

export const deleteAnalysis = (id: string) =>
  apiDelete<{ deleted: number }>(`/api/history/${encodeURIComponent(id)}`);

export const clearHistory = () => apiDelete<{ deleted: number }>("/api/history");

/** Address of the downloadable JSON report; used as a normal download link. */
export const jsonReportUrl = (id: string) => `/api/history/${encodeURIComponent(id)}/report.json`;
