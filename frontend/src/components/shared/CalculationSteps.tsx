// Shows the formula and every substituted calculation step of a calculator result (inside ResultView).
// Used by every calculator module (LAB, ENGINEER); results without steps render nothing.
import { Sigma } from "lucide-react";
import type { ResultEnvelope } from "../../types/api";
import { hasCalculationSteps } from "../../types/calculators";
import { Card } from "../ui/Card";

export function CalculationSteps({ result }: { result: ResultEnvelope }) {
  if (!hasCalculationSteps(result)) return null;
  const { formula, steps } = result.details;
  return (
    <Card className="p-5 break-inside-avoid print:shadow-none">
      <h3 className="flex items-center gap-2 text-sm font-bold uppercase tracking-wide text-ink-subtle">
        <Sigma className="size-4 text-teal" aria-hidden /> Formula and calculation steps
      </h3>
      <p className="mt-3 rounded-xl bg-ivory/80 px-4 py-3 font-mono text-sm text-ink ring-1 ring-line/60" data-testid="lab-formula">
        {formula}
      </p>
      <ol className="mt-4 list-decimal space-y-2 pl-5 text-sm leading-relaxed text-ink-muted marker:font-semibold marker:text-teal">
        {steps.map((step, index) => <li key={index} className="break-words">{step}</li>)}
      </ol>
    </Card>
  );
}
