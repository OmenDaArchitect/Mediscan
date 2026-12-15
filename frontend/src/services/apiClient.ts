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

const REQUEST_TIMEOUT_MS = 30_000;
type Method = "GET" | "POST" | "DELETE";

async function request<T>(method: Method, path: string, body?: unknown, signal?: AbortSignal): Promise<T> {
  const headers: Record<string, string> = { Accept: "application/json" };
  if (body !== undefined) headers["Content-Type"] = "application/json";

  let response: Response;
  try {
    const timeout = AbortSignal.timeout(REQUEST_TIMEOUT_MS);
    response = await fetch(path, {
      method,
      headers,
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
    });
  } catch (cause) {
    if (signal?.aborted) throw cause;
    if (cause instanceof DOMException && cause.name === "TimeoutError") {
      throw new ApiError("The server took too long to respond. Please try again.", "TIMEOUT", 0);
    }
    throw new ApiError(
      "Cannot reach the MEDISCAN server. Check that the backend is running on port 8000.",
      "NETWORK_ERROR",
      0,
    );
  }

  if (!response.ok) {
    const errorBody = (await response.json().catch(() => null)) as ApiErrorBody | null;
    throw new ApiError(
      errorBody?.error?.message ?? `The server responded with status ${response.status}.`,
      errorBody?.error?.code ?? "HTTP_ERROR",
      response.status,
      errorBody?.error?.field,
    );
  }
  return (await response.json()) as T;
}

export const apiGet = <T>(path: string, signal?: AbortSignal) => request<T>("GET", path, undefined, signal);
export const apiPost = <T>(path: string, body: unknown, signal?: AbortSignal) => request<T>("POST", path, body, signal);
export const apiDelete = <T>(path: string) => request<T>("DELETE", path);
