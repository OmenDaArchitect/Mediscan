import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { App } from "../app/App";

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

function mockFetch(ok: boolean) {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    if (!ok) throw new TypeError("Failed to fetch");
    const body = url.endsWith("/modules") ? MODULES : STATUS;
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
    await userEvent.click(await within(section).findByText("MEDISCAN CHEMISTRY"));
    expect(await screen.findByRole("heading", { level: 1, name: "MEDISCAN CHEMISTRY" })).toBeInTheDocument();
    expect(screen.getAllByText("Planned").length).toBeGreaterThan(0);
    expect(screen.getByText(/not available yet/i)).toBeInTheDocument();
  });

  it("shows an error with a retry button when the API is unreachable", async () => {
    mockFetch(false);
    render(<App />);
    expect(await screen.findByText(/could not load modules/i)).toBeInTheDocument();
    expect(screen.getByRole("button", { name: /retry/i })).toBeInTheDocument();
  });
});
