import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../app/App";

// Every module now has a workspace. These tests cover the app shell and the "not available yet"
// page for a planned module, so the workspace registry is replaced with an empty one here.
vi.mock("../features/workspaces", () => ({ MODULE_WORKSPACES: {} }));

const MODULES = ["health", "chemistry", "laboratory", "engineering"].map((id, index) => ({
  id,
  name: `MEDISCAN ${id.toUpperCase()}`,
  tagline: `${id} tagline`,
  description: `${id} description`,
  input_types: ["Input"],
  can_do: ["Can"],
  cannot_do: ["Cannot"],
  features: [{ name: `${id} feature`, description: "desc", status: "planned" }],
  planned_phase: index + 3,
  disclaimer: `${id} disclaimer`,
}));

const STATUS = { status: "ok", app: "MEDISCAN API", version: "0.1.0", environment: "test", python_version: "3.12.0", server_time: "" };

const HISTORY = {
  items: [{ id: "a1", module: "chemistry", title: "Aspirin", summary: "Passes Lipinski", input_summary: {}, created_at: "2026-12-15T10:00:00+00:00" }],
  total: 1,
};

function mockFetch(ok: boolean, history: unknown = { items: [], total: 0 }, status: unknown = STATUS) {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    if (!ok) throw new TypeError("Failed to fetch");
    const body = url.endsWith("/modules") ? MODULES : url.startsWith("/api/history") ? history : status;
    return new Response(JSON.stringify(body), { status: 200, headers: { "Content-Type": "application/json" } });
  }));
}

describe("App", () => {
  beforeEach(() => window.history.pushState({}, "", "/"));
  afterEach(() => vi.unstubAllGlobals());

  it("renders the four module cards from the API", async () => {
    mockFetch(true);
    render(<App />);
    const section = await screen.findByRole("region", { name: /choose an analysis domain/i });
    for (const id of ["HEALTH", "CHEMISTRY", "LABORATORY", "ENGINEERING"]) {
      expect(await within(section).findByText(`MEDISCAN ${id}`)).toBeInTheDocument();
    }
  });

  it("navigates to a module page and labels features as planned", async () => {
    mockFetch(true);
    render(<App />);
    const section = await screen.findByRole("region", { name: /choose an analysis domain/i });
    await userEvent.click(await within(section).findByText("MEDISCAN HEALTH"));
    expect(await screen.findByRole("heading", { level: 1, name: "MEDISCAN HEALTH" })).toBeInTheDocument();
    expect(screen.getAllByText("Planned").length).toBeGreaterThan(0);
    expect(screen.getByText(/not available yet/i)).toBeInTheDocument();
  });

  it("shows an error with a retry button when the API is unreachable", async () => {
    mockFetch(false);
    render(<App />);
    expect(await screen.findByText(/could not load modules/i)).toBeInTheDocument();
    expect(screen.getAllByRole("button", { name: /retry/i }).length).toBeGreaterThan(0);
  });

  it("shows recent analyses on the dashboard with a link to history", async () => {
    mockFetch(true, HISTORY);
    render(<App />);
    const recent = await screen.findByRole("region", { name: /recent analyses/i });
    expect(await within(recent).findByText("Aspirin")).toBeInTheDocument();
    expect(within(recent).getByRole("link", { name: /view all \(1\)/i })).toHaveAttribute("href", "/history");
  });

  it("shows an empty state when there is no history", async () => {
    mockFetch(true);
    render(<App />);
    const recent = await screen.findByRole("region", { name: /recent analyses/i });
    expect(await within(recent).findByText("No analyses yet")).toBeInTheDocument();
  });
  it("shows the API version without a Python version when the server omits it (production)", async () => {
    const { environment: _e, python_version: _p, ...production } = STATUS;
    mockFetch(true, undefined, production);
    render(<App />);
    const [badge] = await screen.findAllByRole("button", { name: /api status: online/i });
    await userEvent.hover(badge);
    const tooltip = await screen.findByRole("tooltip");
    expect(tooltip).toHaveTextContent("Connected to MEDISCAN API v0.1.0 — click to re-check");
    expect(tooltip).not.toHaveTextContent("Python");
  });
});
