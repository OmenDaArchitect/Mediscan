// MEDISCAN LAB workspace: six independent calculators that share one run/result flow.
import { clsx } from "clsx";
import { AlertTriangle, Calculator, Loader2 } from "lucide-react";
import { useState, type ComponentType } from "react";
import { ResultView } from "../../components/shared/ResultView";
import { ErrorState, LoadingState } from "../../components/shared/States";
import { useToast } from "../../components/shared/Toast";
import { Button } from "../../components/ui/Button";
import { useApiResource } from "../../hooks/useApiResource";
import { ApiError } from "../../services/apiClient";
import { fetchLabUnits, runLabCalculator } from "../../services/laboratoryApi";
import type { CalculatorId, LabResult } from "../../types/laboratory";
import { BeerLambertForm } from "./calculators/BeerLambertForm";
import { ConcentrationForm } from "./calculators/ConcentrationForm";
import { DilutionForm } from "./calculators/DilutionForm";
import { ReplicateStatsForm } from "./calculators/ReplicateStatsForm";
import { SolutionPreparationForm } from "./calculators/SolutionPreparationForm";
import { UnitConversionForm } from "./calculators/UnitConversionForm";
import type { CalculatorFormProps } from "./fields";
import { LabSteps } from "./LabSteps";

const CALCULATORS: { id: CalculatorId; label: string; formula: string; Form: ComponentType<CalculatorFormProps> }[] = [
  { id: "solution-preparation", label: "Solution preparation", formula: "m = c × V × M", Form: SolutionPreparationForm },
  { id: "dilution", label: "Dilution", formula: "C₁V₁ = C₂V₂", Form: DilutionForm },
  { id: "concentration-conversion", label: "Concentration conversion", formula: "M ↔ m ↔ g/L ↔ % w/v ↔ % w/w", Form: ConcentrationForm },
  { id: "beer-lambert", label: "Beer–Lambert law", formula: "A = ε · l · c", Form: BeerLambertForm },
  { id: "replicate-statistics", label: "Replicate statistics", formula: "x̄, s, %RSD", Form: ReplicateStatsForm },
  { id: "unit-conversion", label: "Unit converter", formula: "mass, volume, pressure…", Form: UnitConversionForm },
];

export function LaboratoryWorkspace() {
  const units = useApiResource(fetchLabUnits);
  const [active, setActive] = useState<CalculatorId>("solution-preparation");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<{ message: string; field: string | null } | null>(null);
  const [result, setResult] = useState<LabResult | null>(null);
  const { notify } = useToast();

  function choose(id: CalculatorId) {
    setActive(id);
    setError(null);
    setResult(null);
  }

  async function run(body: Record<string, unknown>) {
    setRunning(true);
    setError(null);
    try {
      const calculation = await runLabCalculator(active, body);
      setResult(calculation);
      notify("success", "Calculation complete", "Saved to history.");
    } catch (cause) {
      const message = cause instanceof Error ? cause.message : "The calculation failed.";
      const isInputError = cause instanceof ApiError && (cause.code === "INVALID_INPUT" || cause.code === "VALIDATION_ERROR");
      setError({ message, field: cause instanceof ApiError ? cause.field ?? null : null });
      setResult(null);
      // Input mistakes are shown beside the form; server or network problems also get a toast.
      if (!isInputError) notify("error", "Calculation failed", message);
    } finally {
      setRunning(false);
    }
  }

  if (units.loading && !units.data) return <LoadingState label="Loading calculators…" rows={2} />;
  if (units.error || !units.data)
    return <ErrorState title="Could not load the calculators" message={units.error?.message ?? "Unknown error"} onRetry={units.reload} />;

  const current = CALCULATORS.find((c) => c.id === active)!;
  const Form = current.Form;

  return (
    <div className="space-y-8">
      <div className="print:hidden">
        <div role="tablist" aria-label="Calculators" className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {CALCULATORS.map((c) => (
            <button
              key={c.id}
              type="button"
              role="tab"
              aria-selected={active === c.id}
              onClick={() => choose(c.id)}
              className={clsx(
                "rounded-2xl px-4 py-3 text-left ring-1 transition-all",
                active === c.id ? "bg-forest text-white shadow-sm ring-forest" : "bg-surface text-ink ring-line hover:bg-sand",
              )}
            >
              <span className="block text-sm font-semibold">{c.label}</span>
              <span className={clsx("block font-mono text-xs", active === c.id ? "text-white/75" : "text-ink-subtle")}>{c.formula}</span>
            </button>
          ))}
        </div>

        <div role="tabpanel" aria-label={current.label} className="mt-6">
          <Form
            key={current.id}
            units={units.data}
            errorField={error?.field ?? null}
            onRun={run}
            onClientError={(message, field) => { setResult(null); setError({ message, field }); }}
          >
            {error && (
              <p role="alert" className="flex items-start gap-2 rounded-xl bg-coral-soft/70 px-4 py-3 text-sm text-coral ring-1 ring-coral/20">
                <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden />
                {error.message}
              </p>
            )}
            <div className="flex justify-end">
              <Button type="submit" disabled={running}>
                {running ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <Calculator className="size-4" aria-hidden />}
                {running ? "Calculating…" : "Calculate"}
              </Button>
            </div>
          </Form>
        </div>
      </div>

      {result && (
        <div className="border-t border-line pt-8 print:border-0 print:pt-0">
          <ResultView result={result}>
            <LabSteps result={result} />
          </ResultView>
        </div>
      )}
    </div>
  );
}
