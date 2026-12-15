// One small wrapper around fetch() used by every API call.
// It turns network failures and backend error responses into a single ApiError type,
// so components only need to handle one kind of error.
import type { ApiErrorBody } from "../types/api";

export class ApiError extends Error {
  readonly code: string;
  readonly status: number;
  readonly field?: string | null;

  constructor(message: string, code: string, status: number, field?: string | null) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.status = status;
    this.field = field;
  }
}

const REQUEST_TIMEOUT_MS = 15_000;

export async function apiGet<T>(path: string, signal?: AbortSignal): Promise<T> {
  let response: Response;
  try {
    const timeout = AbortSignal.timeout(REQUEST_TIMEOUT_MS);
    response = await fetch(path, {
      headers: { Accept: "application/json" },
      signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
    });
  } catch (cause) {
    if (cause instanceof DOMException && cause.name === "AbortError") throw cause;
    throw new ApiError(
      "Cannot reach the MEDISCAN server. Check that the backend is running on port 8000.",
      "NETWORK_ERROR",
      0,
    );
  }

  if (!response.ok) {
    const body = (await response.json().catch(() => null)) as ApiErrorBody | null;
    throw new ApiError(
      body?.error?.message ?? `The server responded with status ${response.status}.`,
      body?.error?.code ?? "HTTP_ERROR",
      response.status,
      body?.error?.field,
    );
  }
  return (await response.json()) as T;
}
