import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/shared/Toast";
import { EngineeringWorkspace } from "../features/engineering/EngineeringWorkspace";
import { ENG_UNITS } from "./fixtures/engUnits";

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

// Shape of a real backend reply (10 kN on a Ø10 mm bar: A = 78.5398 mm², σ = 127.324 MPa).
const STRESS_RESULT = {
  status: "success", module: "engineering", analysis_id: "eng-1", created_at: "2026-12-15T10:00:00+00:00",
  title: "Normal stress", summary: "Normal stress σ = 127.324 MPa (tensile).",
  metrics: [{ key: "stress", label: "Normal stress σ", value: 127.324, unit: "MPa", kind: "calculated", description: null, group: "Results" }],
  warnings: [], assumptions: ["Uniform stress over the section."],
  limitations: ["Educational calculation only. It is not a structural safety assessment, design check, certification or engineering approval."],
  provenance: [],
  details: { calculator: "stress_strain", formula: "σ = F / A", mode: "stress", steps: ["A = π·d²/4 = 78.5398 mm²", "σ = F/A = 127.324 MPa"] },
};

const AWAITING = {
  status: "awaiting_verified_data", message: "Material data is awaiting verification.", material_count: 0,
  categories: ["steel"], bases: ["typical"], properties: [{ key: "density", label: "Density ρ", unit: "kg/m³" }], sources: [],
};

// FICTITIOUS test materials — never real data.
const value = (v: number) => ({ value: v, unit: "kg/m³", basis: "typical", temperature_c: 20, source_id: "test-src", table_page: "T1", notes: null });
const TEST_MATERIALS = [
  { id: "test-a", name: "Test alloy A", designation: "TA-1", category: "steel", condition: null, form: null, notes: null, properties: { density: value(2000) } },
  { id: "test-b", name: "Test alloy B", designation: "TB-2", category: "steel", condition: null, form: null, notes: null, properties: { density: value(8000) } },
];
const COMPARISON = {
  ...STRESS_RESULT, analysis_id: "eng-2", title: "Material comparison", summary: "Reference property values side by side.",
  metrics: [{ key: "test-a.density", label: "Density ρ", value: 2000, unit: "kg/m³", kind: "reference", description: null, group: "Test alloy A" }],
  details: { calculator: "material_comparison", formula: "E / ρ", steps: [], materials: TEST_MATERIALS, properties: AWAITING.properties },
};

/** Fake backend: answers GETs, records POSTs and replies with `reply`. */
function mockBackend(reply: () => Response = () => json(STRESS_RESULT), materials: "awaiting" | "available" = "awaiting") {
  const requests: { url: string; body: Record<string, unknown> }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    if (url === "/api/engineering/units") return json(ENG_UNITS);
    if (url === "/api/engineering/materials/status")
      return json(materials === "awaiting" ? AWAITING : { ...AWAITING, status: "available", message: null, material_count: 2 });
    if (url === "/api/engineering/materials") return json(TEST_MATERIALS);
    requests.push({ url, body: JSON.parse(String(init?.body)) });
    return reply();
  }));
  return requests;
}

const renderWorkspace = async () => {
  render(<ToastProvider><EngineeringWorkspace /></ToastProvider>);
  await screen.findByRole("tablist", { name: "Calculators" });
};
const user = () => userEvent.setup();
const calculate = (u: ReturnType<typeof user>) => u.click(screen.getByRole("button", { name: /^calculate$/i }));

describe("ENGINEER workspace", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("offers five calculators and the material browser with an educational disclaimer", async () => {
    mockBackend();
    await renderWorkspace();
    expect(screen.getAllByRole("tab")).toHaveLength(6);
    expect(screen.getByText(/not a structural safety assessment/i)).toBeInTheDocument();
  });

  it("stress sends force, section and diameter and shows formula, steps and toast", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.type(screen.getByLabelText("Axial force F"), "10");
    await u.type(screen.getByLabelText("Diameter d"), "10");
    await calculate(u);

    expect(await screen.findByRole("heading", { name: "Normal stress" })).toBeInTheDocument();
    expect(requests[0]).toEqual({
      url: "/api/engineering/stress-strain",
      body: {
        mode: "stress", section: "circle", force: 10, diameter: 10,
        force_unit: "kN", area_unit: "mm²", dimension_unit: "mm", length_unit: "mm", stress_unit: "MPa", modulus_unit: "GPa",
      },
    });
    expect(screen.getByTestId("lab-formula")).toHaveTextContent("σ = F / A");
    expect(screen.getByText("σ = F/A = 127.324 MPa")).toBeInTheDocument();
    expect(screen.getByTestId("metric-stress")).toHaveTextContent("127.324 MPa");
    expect(screen.getByText("Calculation complete")).toBeInTheDocument();
  });

  it("Hooke's law sends null for the value being solved for", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByLabelText("Hooke's law E = σ/ε"));
    expect(screen.getByLabelText("Young's modulus E")).toBeDisabled();
    await u.type(screen.getByLabelText("Stress σ"), "250");
    await u.type(screen.getByLabelText("Strain ε"), "0.00125");
    await calculate(u);
    await screen.findByRole("heading", { name: "Normal stress" });
    expect(requests[0].body).toMatchObject({ mode: "hooke", stress: 250, strain: 0.00125, modulus: null });
  });

  it("rotational power sends torque and speed with the chosen units", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /work, power, torque/i }));
    await u.click(screen.getByLabelText("Rotational power P = τ·ω"));
    await u.type(screen.getByLabelText("Torque τ"), "15");
    await u.type(screen.getByLabelText("Rotational speed"), "3000");
    await u.selectOptions(screen.getByLabelText("Show power in"), "kW");
    await calculate(u);
    await screen.findByRole("heading", { name: "Normal stress" });
    expect(requests[0]).toMatchObject({
      url: "/api/engineering/work-power-torque",
      body: { mode: "rotational_power", torque: 15, angular_velocity: 3000, angular_velocity_unit: "rpm", power_unit: "kW" },
    });
    expect(requests[0].body).not.toHaveProperty("force");
  });

  it("thermal expansion can use start and end temperatures instead of ΔT", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /thermal expansion/i }));
    await u.type(screen.getByLabelText("Expansion coefficient α"), "12");
    await u.type(screen.getByLabelText("Original length L₀"), "1000");
    await u.click(screen.getByLabelText("Start and end temperatures"));
    await u.type(screen.getByLabelText("Start temperature T₁"), "20");
    await u.type(screen.getByLabelText("End temperature T₂"), "70");
    await calculate(u);
    await screen.findByRole("heading", { name: "Normal stress" });
    expect(requests[0].body).toMatchObject({ mode: "linear", alpha: 12, original_length: 1000, t1: 20, t2: 70, temperature_unit: "°C" });
    expect(requests[0].body).not.toHaveProperty("delta_t");
  });

  it("shows the server's message and highlights the field when input is invalid", async () => {
    mockBackend(() => json({ status: "error", error: { code: "INVALID_INPUT", message: "Diameter must be greater than zero.", field: "diameter" } }, 400));
    const u = user();
    await renderWorkspace();
    await u.type(screen.getByLabelText("Axial force F"), "10");
    await u.type(screen.getByLabelText("Diameter d"), "0");
    await calculate(u);
    expect(await screen.findByRole("alert")).toHaveTextContent("Diameter must be greater than zero.");
    expect(screen.getByLabelText("Diameter d")).toHaveAttribute("aria-invalid", "true");
    expect(screen.queryByText("Calculation complete")).not.toBeInTheDocument();
  });

  it("material browser says it is awaiting verified data and offers no comparison", async () => {
    mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /materials/i }));
    const panel = await screen.findByTestId("materials-awaiting");
    expect(within(panel).getByText("Awaiting verified data")).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: /compare/i })).not.toBeInTheDocument();
  });

  it("compares selected materials and draws the table and chart", async () => {
    const requests = mockBackend(() => json(COMPARISON), "available");
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /materials/i }));
    const compare = await screen.findByRole("button", { name: /compare/i });
    expect(compare).toBeDisabled();
    await u.click(screen.getByRole("checkbox", { name: /test alloy a/i }));
    await u.click(screen.getByRole("checkbox", { name: /test alloy b/i }));
    await u.click(compare);

    expect(await screen.findByTestId("comparison-table")).toBeInTheDocument();
    expect(requests[0]).toEqual({ url: "/api/engineering/materials/compare", body: { material_ids: ["test-a", "test-b"], properties: null } });
    const chart = screen.getByTestId("property-chart");
    expect(within(chart).getByText("8000 kg/m³")).toBeInTheDocument();
    expect(screen.getByText("Comparison complete")).toBeInTheDocument();
  });
});
