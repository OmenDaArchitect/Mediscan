import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../app/App";

const ITEM = { id: "a1", module: "chemistry", title: "Aspirin", summary: "Passes Lipinski", input_summary: {}, created_at: "2026-12-15T10:00:00+00:00" };
const RESULT = {
  status: "success", module: "chemistry", analysis_id: "a1", created_at: ITEM.created_at, title: "Aspirin",
  summary: "Passes all four rules.", metrics: [], warnings: [], assumptions: [], limitations: [], provenance: [], details: {},
};

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

/** A tiny in-memory fake of the history API. */
function mockBackend() {
  let items = [ITEM];
  const calls: string[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    const method = init?.method ?? "GET";
    calls.push(`${method} ${url}`);
    if (url.endsWith("/modules")) return json([]);
    if (method === "DELETE" && url === "/api/history") { const n = items.length; items = []; return json({ status: "deleted", deleted: n }); }
    if (method === "DELETE") { items = items.filter((i) => !url.endsWith(i.id)); return json({ status: "deleted", deleted: 1 }); }
    if (url.startsWith("/api/history?")) return json({ items, total: items.length });
    if (url === "/api/history/a1") return json(RESULT);
    return json({ status: "ok" });
  }));
  return calls;
}

describe("History page", () => {
  beforeEach(() => {
    window.history.pushState({}, "", "/history");
    vi.spyOn(window, "confirm").mockReturnValue(true);
  });
  afterEach(() => { vi.unstubAllGlobals(); vi.restoreAllMocks(); });

  it("lists saved analyses and opens one", async () => {
    mockBackend();
    render(<App />);
    await userEvent.click(await screen.findByRole("link", { name: /aspirin/i }));
    expect(await screen.findByRole("heading", { name: "Aspirin" })).toBeInTheDocument();
    expect(screen.getByText("Passes all four rules.")).toBeInTheDocument();
  });

  it("deletes one analysis and shows a toast", async () => {
    const calls = mockBackend();
    render(<App />);
    await userEvent.click(await screen.findByRole("button", { name: /delete analysis aspirin/i }));
    expect(await screen.findByText("Analysis deleted")).toBeInTheDocument();
    expect(calls).toContain("DELETE /api/history/a1");
    expect(await screen.findByText("No saved analyses")).toBeInTheDocument();
  });

  it("clears all history after confirmation", async () => {
    const calls = mockBackend();
    render(<App />);
    await userEvent.click(await screen.findByRole("button", { name: /clear history/i }));
    expect(await screen.findByText("History cleared")).toBeInTheDocument();
    expect(calls).toContain("DELETE /api/history");
  });

  it("does nothing when deletion is cancelled", async () => {
    const calls = mockBackend();
    vi.mocked(window.confirm).mockReturnValue(false);
    render(<App />);
    await userEvent.click(await screen.findByRole("button", { name: /delete analysis aspirin/i }));
    expect(calls.some((c) => c.startsWith("DELETE"))).toBe(false);
  });
});
