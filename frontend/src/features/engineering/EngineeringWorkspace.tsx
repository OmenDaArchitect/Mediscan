// MEDISCAN ENGINEER workspace: five calculators and the material browser, sharing one run/result flow.
import { clsx } from "clsx";
import { AlertTriangle, Calculator, Loader2 } from "lucide-react";
import { useState, type ComponentType } from "react";
import { ResultView } from "../../components/shared/ResultView";
import { ErrorState, LoadingState } from "../../components/shared/States";
import { useToast } from "../../components/shared/Toast";
import { Button } from "../../components/ui/Button";
import { useApiResource } from "../../hooks/useApiResource";
import { ApiError } from "../../services/apiClient";
import { compareMaterials, fetchEngUnits, runEngCalculator } from "../../services/engineeringApi";
import type { ResultEnvelope } from "../../types/api";
import type { EngCalculatorId } from "../../types/engineering";
import { EngUnitConversionForm } from "./calculators/EngUnitConversionForm";
import { ForceMotionForm } from "./calculators/ForceMotionForm";
import { StressStrainForm } from "./calculators/StressStrainForm";
import { ThermalExpansionForm } from "./calculators/ThermalExpansionForm";
import { WorkPowerTorqueForm } from "./calculators/WorkPowerTorqueForm";
import { EngineeringExtras } from "./EngineeringExtras";
import type { EngFormProps } from "./formKit";
import { MaterialsBrowser } from "./MaterialsBrowser";

type TabId = EngCalculatorId | "materials";

const CALCULATORS: { id: EngCalculatorId; label: string; formula: string; Form: ComponentType<EngFormProps> }[] = [
  { id: "stress-strain", label: "Stress and strain", formula: "σ = F/A, ε = ΔL/L₀", Form: StressStrainForm },
  { id: "force-motion", label: "Force and motion", formula: "F = m·a, v = u + a·t", Form: ForceMotionForm },
  { id: "work-power-torque", label: "Work, power, torque", formula: "W = F·d, P = τ·ω", Form: WorkPowerTorqueForm },
  { id: "thermal-expansion", label: "Thermal expansion", formula: "ΔL = α·L₀·ΔT", Form: ThermalExpansionForm },
  { id: "unit-conversion", label: "Unit converter", formula: "N, MPa, ksi, kWh, hp…", Form: EngUnitConversionForm },
];
const TABS: { id: TabId; label: string; formula: string }[] = [
  ...CALCULATORS,
  { id: "materials", label: "Materials", formula: "compare sourced values" },
];

const DISCLAIMER =
  "Educational calculations only. Results are not a structural safety assessment, design check, certification or engineering approval.";

export function EngineeringWorkspace() {
  const units = useApiResource(fetchEngUnits);
  const [active, setActive] = useState<TabId>("stress-strain");
  const [running, setRunning] = useState(false);
  const [error, setError] = useState<{ message: string; field: string | null } | null>(null);
  const [result, setResult] = useState<ResultEnvelope | null>(null);
  const { notify } = useToast();

  function choose(id: TabId) {
    setActive(id);
    setError(null);
    setResult(null);
  }

  async function execute(request: () => Promise<ResultEnvelope>, done: string) {
    setRunning(true);
    setError(null);
    try {
      setResult(await request());
      notify("success", done, "Saved to history.");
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

  const current = TABS.find((t) => t.id === active)!;
  const calculator = CALCULATORS.find((c) => c.id === active);
  const errorBox = error && (
    <p role="alert" className="flex items-start gap-2 rounded-xl bg-coral-soft/70 px-4 py-3 text-sm text-coral ring-1 ring-coral/20">
      <AlertTriangle className="mt-0.5 size-4 shrink-0" aria-hidden />
      {error.message}
    </p>
  );

  return (
    <div className="space-y-8">
      <div className="print:hidden">
        <p className="mb-4 rounded-xl bg-amber-soft/60 px-4 py-3 text-sm text-[#8a4f12] ring-1 ring-amber/30">{DISCLAIMER}</p>
        <div role="tablist" aria-label="Calculators" className="grid grid-cols-2 gap-2 sm:grid-cols-3">
          {TABS.map((t) => (
            <button
              key={t.id}
              type="button"
              role="tab"
              aria-selected={active === t.id}
              onClick={() => choose(t.id)}
              className={clsx(
                "rounded-2xl px-4 py-3 text-left ring-1 transition-all",
                active === t.id ? "bg-forest text-white shadow-sm ring-forest" : "bg-surface text-ink ring-line hover:bg-sand",
              )}
            >
              <span className="block text-sm font-semibold">{t.label}</span>
              <span className={clsx("block font-mono text-xs", active === t.id ? "text-white/75" : "text-ink-subtle")}>{t.formula}</span>
            </button>
          ))}
        </div>

        <div role="tabpanel" aria-label={current.label} className="mt-6 space-y-4">
          {calculator ? (
            <calculator.Form
              key={calculator.id}
              units={units.data}
              errorField={error?.field ?? null}
              onRun={(body) => execute(() => runEngCalculator(calculator.id, body), "Calculation complete")}
              onClientError={(message, field) => { setResult(null); setError({ message, field }); }}
            >
              {errorBox}
              <div className="flex justify-end">
                <Button type="submit" disabled={running}>
                  {running ? <Loader2 className="size-4 animate-spin" aria-hidden /> : <Calculator className="size-4" aria-hidden />}
                  {running ? "Calculating…" : "Calculate"}
                </Button>
              </div>
            </calculator.Form>
          ) : (
            <>
              <MaterialsBrowser running={running} onCompare={(ids) => execute(() => compareMaterials(ids, null), "Comparison complete")} />
              {errorBox}
            </>
          )}
        </div>
      </div>

      {result && (
        <div className="border-t border-line pt-8 print:border-0 print:pt-0">
          <ResultView result={result}>
            <EngineeringExtras result={result} />
          </ResultView>
        </div>
      )}
    </div>
  );
}
