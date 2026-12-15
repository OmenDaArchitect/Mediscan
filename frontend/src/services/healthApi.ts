import type { ResultEnvelope } from "../types/api";
import type { HealthLimits } from "../types/health";
import { apiGet, apiPostBinary } from "./apiClient";

export const fetchHealthLimits = (signal?: AbortSignal) => apiGet<HealthLimits>("/api/health/limits", signal);

/** Sends the image bytes (not the file name) for analysis; the result is saved to history. */
export const analyseImage = (file: File) => apiPostBinary<ResultEnvelope>("/api/health/image-quality", file);
