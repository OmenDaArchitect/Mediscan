import { afterEach, describe, expect, it, vi } from "vitest";
import { apiPost, apiPostBinary } from "../services/apiClient";

describe("apiClient", () => {
  afterEach(() => vi.unstubAllGlobals());

  const capture = () => {
    const calls: RequestInit[] = [];
    vi.stubGlobal("fetch", vi.fn(async (_url: string, init: RequestInit) => {
      calls.push(init);
      return new Response("{}", { status: 200, headers: { "Content-Type": "application/json" } });
    }));
    return calls;
  };

  it("sends objects as JSON", async () => {
    const calls = capture();
    await apiPost("/x", { a: 1 });
    expect((calls[0].headers as Record<string, string>)["Content-Type"]).toBe("application/json");
    expect(calls[0].body).toBe('{"a":1}');
  });

  it("sends a file as the raw body with its own type", async () => {
    const calls = capture();
    const file = new File([new Uint8Array([137, 80, 78, 71])], "scan.png", { type: "image/png" });
    await apiPostBinary("/x", file);
    expect((calls[0].headers as Record<string, string>)["Content-Type"]).toBe("image/png");
    expect(calls[0].body).toBe(file);
  });
});
