import type { ModuleInfo, SystemStatus } from "../types/api";
import { apiGet } from "./apiClient";

export const fetchSystemStatus = (signal?: AbortSignal) =>
  apiGet<SystemStatus>("/api/system/status", signal);

export const fetchModules = (signal?: AbortSignal) =>
  apiGet<ModuleInfo[]>("/api/system/modules", signal);
