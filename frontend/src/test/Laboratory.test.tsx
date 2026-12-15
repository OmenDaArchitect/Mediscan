import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/shared/Toast";
import { parseValues } from "../features/laboratory/calculators/ReplicateStatsForm";
import { needsDensity, needsMolarMass } from "../features/laboratory/calculators/ConcentrationForm";
import { LaboratoryWorkspace } from "../features/laboratory/LaboratoryWorkspace";
import { LAB_UNITS } from "./fixtures/labUnits";

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

// Shape of a real backend reply (values worked by hand for 0.1 mol/L × 0.25 L × 58.44 g/mol).
const SOLUTION_RESULT = {
  status: "success", module: "laboratory", analysis_id: "lab-1", created_at: "2026-12-15T10:00:00+00:00",
  title: "Solution preparation", summary: "Weigh 1.461 g of solute and make up to 250 mL to obtain 0.1 mol/L.",
  metrics: [{ key: "mass", label: "Mass to weigh", value: 1.461, unit: "g", kind: "calculated", description: null, group: "Results" }],
  warnings: [], assumptions: ["Made up to volume."], limitations: [], provenance: [],
  details: { calculator: "solution_preparation", formula: "m = c × V × M", steps: ["n = 0.1 × 0.25 = 0.025 mol", "m = 0.025 × 58.44 = 1.461 g"] },
};

/** Fake backend: answers the unit catalogue, records calculator requests and replies with `reply`. */
function mockBackend(reply: Response | (() => Response) = () => json(SOLUTION_RESULT)) {
  const requests: { url: string; body: Record<string, unknown> }[] = [];
  vi.stubGlobal("fetch", vi.fn(async (url: string, init?: RequestInit) => {
    if (url === "/api/laboratory/units") return json(LAB_UNITS);
    requests.push({ url, body: JSON.parse(String(init?.body)) });
    return typeof reply === "function" ? reply() : reply;
  }));
  return requests;
}

const renderWorkspace = async () => {
  render(<ToastProvider><LaboratoryWorkspace /></ToastProvider>);
  await screen.findByRole("tablist", { name: "Calculators" });
};
const user = () => userEvent.setup();
const calculate = (u: ReturnType<typeof user>) => u.click(screen.getByRole("button", { name: /^calculate$/i }));

describe("LAB workspace", () => {
  afterEach(() => vi.unstubAllGlobals());

  it("offers six calculators", async () => {
    mockBackend();
    await renderWorkspace();
    expect(screen.getAllByRole("tab")).toHaveLength(6);
  });

  it("solution preparation sends values and units and shows formula, steps and toast", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.type(screen.getByLabelText("Target concentration"), "0.1");
    await u.type(screen.getByLabelText("Final volume"), "250");
    await u.type(screen.getByLabelText("Molar mass"), "58.44");
    await calculate(u);

    expect(await screen.findByRole("heading", { name: "Solution preparation" })).toBeInTheDocument();
    expect(requests[0]).toEqual({
      url: "/api/laboratory/solution-preparation",
      body: { concentration: 0.1, concentration_unit: "mol/L", volume: 250, volume_unit: "mL", molar_mass: 58.44, purity_percent: null, output_mass_unit: "g" },
    });
    expect(screen.getByTestId("lab-formula")).toHaveTextContent("m = c × V × M");
    expect(screen.getByText("m = 0.025 × 58.44 = 1.461 g")).toBeInTheDocument();
    expect(screen.getByTestId("metric-mass")).toHaveTextContent("1.461 g");
    expect(screen.getByText("Calculation complete")).toBeInTheDocument();
  });

  it("dilution sends null for the value being solved for", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /dilution/i }));
    await u.click(screen.getByLabelText("V₂"));
    expect(screen.getByLabelText("Final volume V₂")).toBeDisabled();
    await u.type(screen.getByLabelText("Stock concentration C₁"), "1");
    await u.type(screen.getByLabelText("Stock volume V₁"), "10");
    await u.type(screen.getByLabelText("Final concentration C₂"), "0.1");
    await u.selectOptions(screen.getByLabelText("Final concentration C₂ unit"), "mmol/L");
    await calculate(u);
    await screen.findByText("Calculation complete");
    expect(requests[0].body).toEqual({ c1: 1, c1_unit: "mol/L", v1: 10, v1_unit: "mL", c2: 0.1, c2_unit: "mmol/L", v2: null, v2_unit: "mL" });
  });

  it("concentration conversion asks only for the data the conversion needs", async () => {
    mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /concentration conversion/i }));
    // default: % w/v → molarity needs molar mass only
    expect(screen.getByLabelText("Molar mass of solute")).toBeInTheDocument();
    expect(screen.queryByLabelText("Solution density")).not.toBeInTheDocument();
    await u.selectOptions(screen.getByLabelText("Convert to"), "percent_ww");
    expect(screen.queryByLabelText("Molar mass of solute")).not.toBeInTheDocument();
    expect(screen.getByLabelText("Solution density")).toBeInTheDocument();
  });

  it("Beer–Lambert sends the path unit and the unknown as null", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /beer–lambert/i }));
    await u.type(screen.getByLabelText("Absorbance A"), "0.622");
    await u.type(screen.getByLabelText("Molar absorption coefficient ε"), "6220");
    await u.selectOptions(screen.getByLabelText("Path length l unit"), "mm");
    await u.clear(screen.getByLabelText("Path length l"));
    await u.type(screen.getByLabelText("Path length l"), "10");
    await calculate(u);
    await screen.findByText("Calculation complete");
    expect(requests[0].body).toEqual({ absorbance: 0.622, epsilon: 6220, path_length: 10, path_length_unit: "mm", concentration: null, concentration_unit: "mol/L" });
  });

  it("replicate statistics parses the list and catches text that is not a number", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /replicate statistics/i }));
    await u.type(screen.getByLabelText("Replicate values"), "10.1, 10.3 abc");
    await calculate(u);
    expect(screen.getByRole("alert")).toHaveTextContent('"abc" is not a number');
    expect(requests).toHaveLength(0);

    await u.clear(screen.getByLabelText("Replicate values"));
    await u.type(screen.getByLabelText("Replicate values"), "10.1, 10.3\n9.9 10.2;10.0");
    await u.type(screen.getByLabelText("Unit label (optional)"), "mg");
    await calculate(u);
    await screen.findByText("Calculation complete");
    expect(requests[0].body).toEqual({ values: [10.1, 10.3, 9.9, 10.2, 10.0], unit: "mg", reference: null });
  });

  it("unit converter switches the unit lists with the quantity", async () => {
    const requests = mockBackend();
    const u = user();
    await renderWorkspace();
    await u.click(screen.getByRole("tab", { name: /unit converter/i }));
    await u.selectOptions(screen.getByLabelText("Quantity"), "pressure");
    const from = screen.getByLabelText("From");
    expect(within(from).getByRole("option", { name: /mmHg/ })).toBeInTheDocument();
    await u.selectOptions(from, "atm");
    await u.selectOptions(screen.getByLabelText("To"), "mmHg");
    await u.type(screen.getByLabelText("Value"), "1");
    await calculate(u);
    await screen.findByText("Calculation complete");
    expect(requests[0].body).toEqual({ category: "pressure", value: 1, from_unit: "atm", to_unit: "mmHg" });
  });

  it("shows the server's validation message beside the form and highlights the field", async () => {
    mockBackend(() => json({ status: "error", error: { code: "INVALID_INPUT", message: "Final volume must be greater than zero.", field: "volume" } }, 400));
    const u = user();
    await renderWorkspace();
    await u.type(screen.getByLabelText("Final volume"), "0");
    await calculate(u);
    expect(await screen.findByRole("alert")).toHaveTextContent("Final volume must be greater than zero.");
    expect(screen.getByLabelText("Final volume")).toHaveAttribute("aria-invalid", "true");
    expect(screen.queryByText("Calculation failed")).not.toBeInTheDocument();
  });

  it("shows a toast when the server cannot be reached", async () => {
    mockBackend(() => { throw new TypeError("Failed to fetch"); });
    const u = user();
    await renderWorkspace();
    await calculate(u);
    expect(await screen.findByText("Calculation failed")).toBeInTheDocument();
  });
});

describe("LAB helpers", () => {

  it("parseValues accepts common separators and reports the first bad entry", () => {
    expect(parseValues("1, 2;3\n4  5")).toEqual({ values: [1, 2, 3, 4, 5] });
    expect(parseValues("1.5e-3 -2")).toEqual({ values: [0.0015, -2] });
    expect(parseValues("1, two, 3")).toEqual({ invalid: "two" });
  });

  it("knows which conversions need molar mass and density (same rule as the backend)", () => {
    expect(needsMolarMass("mass_concentration", "percent_wv")).toBe(false);
    expect(needsMolarMass("molarity", "mass_concentration")).toBe(true);
    expect(needsMolarMass("molality", "percent_ww")).toBe(true);
    expect(needsDensity("percent_wv", "percent_ww")).toBe(true);
    expect(needsDensity("molarity", "percent_wv")).toBe(false);
  });
});
