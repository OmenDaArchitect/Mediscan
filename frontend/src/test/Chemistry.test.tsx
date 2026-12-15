import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { ToastProvider } from "../components/shared/Toast";
import { ChemistryWorkspace } from "../features/chemistry/ChemistryWorkspace";

// Shape of a real backend response (values as calculated by RDKit for aspirin).
const ASPIRIN = {
  status: "success", module: "chemistry", analysis_id: "a1", created_at: "2026-12-15T10:00:00+00:00",
  title: "Aspirin", summary: "Aspirin (C9H8O4, 180.16 g/mol) meets all four Lipinski Rule of Five limits.",
  metrics: [{ key: "molecular_weight", label: "Molecular weight", value: 180.159, unit: "g/mol", kind: "calculated", description: null, group: "Core descriptors" }],
  warnings: [], assumptions: [], limitations: [], provenance: [],
  details: {
    input_smiles: "CC(=O)Oc1ccccc1C(=O)O", canonical_smiles: "CC(=O)Oc1ccccc1C(=O)O",
    structure_svg: "<svg xmlns='http://www.w3.org/2000/svg'></svg>",
    lipinski: { violations: 0, passes: true, rules: [
      { key: "molecular_weight", label: "Molecular weight ≤ 500 g/mol", value: 180.159, limit: 500, unit: "g/mol", passed: true },
      { key: "logp", label: "LogP ≤ 5", value: 1.31, limit: 5, unit: null, passed: true },
    ] },
  },
};

const json = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

const renderWorkspace = () => render(<ToastProvider><ChemistryWorkspace /></ToastProvider>);

describe("Chemistry workspace", () => {
  let fetchMock: ReturnType<typeof vi.fn>;
  beforeEach(() => { fetchMock = vi.fn(); vi.stubGlobal("fetch", fetchMock); });
  afterEach(() => vi.unstubAllGlobals());

  it("analyses an example molecule and shows structure, Lipinski rules and a toast", async () => {
    fetchMock.mockResolvedValue(json(ASPIRIN));
    renderWorkspace();
    await userEvent.click(screen.getByRole("button", { name: "Aspirin" }));
    expect(screen.getByLabelText("SMILES")).toHaveValue("CC(=O)Oc1ccccc1C(=O)O");
    await userEvent.click(screen.getByRole("button", { name: /analyse molecule/i }));

    expect(await screen.findByRole("heading", { name: "Aspirin" })).toBeInTheDocument();
    expect(screen.getByRole("img", { name: /structure of aspirin/i })).toHaveAttribute("src", expect.stringMatching(/^data:image\/svg\+xml/));
    expect(screen.getByText("Meets the rule")).toBeInTheDocument();
    expect(screen.getByText("LogP ≤ 5")).toBeInTheDocument();
    expect(screen.getByText("Analysis complete")).toBeInTheDocument();

    const [url, init] = fetchMock.mock.calls[0];
    expect(url).toBe("/api/chemistry/analyze");
    expect(JSON.parse(init.body)).toEqual({ smiles: "CC(=O)Oc1ccccc1C(=O)O", name: "Aspirin" });
  });

  it("shows the server's message next to the field for invalid SMILES", async () => {
    fetchMock.mockResolvedValue(json({ status: "error", error: { code: "INVALID_SMILES", message: "The SMILES could not be read: unclosed ring.", field: "smiles" } }, 400));
    renderWorkspace();
    await userEvent.type(screen.getByLabelText("SMILES"), "C1CC");
    await userEvent.click(screen.getByRole("button", { name: /analyse molecule/i }));
    expect(await screen.findByRole("alert")).toHaveTextContent("unclosed ring");
    expect(screen.getByLabelText("SMILES")).toHaveAttribute("aria-invalid", "true");
  });

  it("asks for input instead of calling the server when the field is empty", async () => {
    renderWorkspace();
    await userEvent.click(screen.getByRole("button", { name: /analyse molecule/i }));
    expect(screen.getByRole("alert")).toHaveTextContent(/enter a smiles/i);
    expect(fetchMock).not.toHaveBeenCalled();
  });
});
