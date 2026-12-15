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
  // A File/Blob is sent as-is (raw bytes, its own type); anything else as JSON.
  const isBinary = body instanceof Blob;
  if (body !== undefined) headers["Content-Type"] = isBinary ? body.type || "application/octet-stream" : "application/json";

  let response: Response;
  try {
    const timeout = AbortSignal.timeout(REQUEST_TIMEOUT_MS);
    response = await fetch(path, {
      method,
      headers,
      body: body === undefined ? undefined : isBinary ? body : JSON.stringify(body),
      signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
    });
  } catch (cause) {
    if (signal?.aborted) throw cause;
    if (cause instanceof DOMException && cause.name === "TimeoutError") {
      throw new ApiError("The server took too long to respond. Please try again.", "TIMEOUT", 0);
    }
    throw new ApiError(
      "Cannot reach the MEDISCAN server. Check your connection and try again (locally: is the backend running?).",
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
/** Upload a file as the raw request body (no multipart form), e.g. an image for HEALTH. */
export const apiPostBinary = <T>(path: string, file: Blob, signal?: AbortSignal) => request<T>("POST", path, file, signal);
export const apiDelete = <T>(path: string) => request<T>("DELETE", path);
