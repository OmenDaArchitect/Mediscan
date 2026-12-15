import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";
import { ResultView } from "../components/shared/ResultView";
import type { ResultEnvelope } from "../types/api";

const RESULT: ResultEnvelope = {
  status: "success",
  module: "chemistry",
  analysis_id: "11111111-1111-1111-1111-111111111111",
  created_at: "2026-12-15T10:00:00+00:00",
  title: "Aspirin",
  summary: "Passes all four Lipinski rules.",
  metrics: [
    { key: "mw", label: "Molecular weight", value: 180.15899999, unit: "g/mol", kind: "calculated", description: null, group: "Descriptors" },
    { key: "hbd", label: "H-bond donors", value: 1, unit: null, kind: "calculated", description: "OH and NH groups", group: "Descriptors" },
    { key: "pass", label: "Rule of Five", value: true, unit: null, kind: "calculated", description: null, group: "Lipinski" },
  ],
  warnings: ["Example warning"],
  assumptions: ["Neutral molecule"],
  limitations: ["Not a drug recommendation"],
  provenance: [{ source: "RDKit", detail: "Descriptors module", version: "2026.09", kind: "calculated", url: null }],
  details: {},
};

describe("ResultView", () => {
  it("shows title, summary, grouped metrics with units, notes and sources", () => {
    render(<ResultView result={RESULT}><p>Module extra</p></ResultView>);
    expect(screen.getByRole("heading", { name: "Aspirin" })).toBeInTheDocument();
    expect(screen.getByText("Passes all four Lipinski rules.")).toBeInTheDocument();
    expect(screen.getByTestId("metric-mw")).toHaveTextContent("180.159 g/mol");
    expect(screen.getByTestId("metric-pass")).toHaveTextContent("Yes");
    expect(screen.getByText("Descriptors")).toBeInTheDocument();
    expect(screen.getByText("Lipinski")).toBeInTheDocument();
    expect(screen.getByText("Example warning")).toBeInTheDocument();
    expect(screen.getByText("Neutral molecule")).toBeInTheDocument();
    expect(screen.getByText("Not a drug recommendation")).toBeInTheDocument();
    expect(screen.getByText("RDKit")).toBeInTheDocument();
    expect(screen.getByText("Module extra")).toBeInTheDocument();
  });

  it("offers print and a JSON download for saved results", () => {
    render(<ResultView result={RESULT} />);
    expect(screen.getByRole("button", { name: /print report/i })).toBeInTheDocument();
    expect(screen.getByRole("link", { name: /json/i })).toHaveAttribute("href", `/api/history/${RESULT.analysis_id}/report.json`);
  });

  it("hides the JSON download when the result was not saved", () => {
    render(<ResultView result={{ ...RESULT, analysis_id: null }} />);
    expect(screen.queryByRole("link", { name: /json/i })).not.toBeInTheDocument();
  });
});
