// ENGINEER visuals inside ResultView: calculation steps, plus the table and chart for comparisons.
import { CalculationSteps } from "../../components/shared/CalculationSteps";
import type { ResultEnvelope } from "../../types/api";
import { MaterialComparison } from "./MaterialComparison";

export function EngineeringExtras({ result }: { result: ResultEnvelope }) {
  return (
    <>
      <MaterialComparison result={result} />
      <CalculationSteps result={result} />
    </>
  );
}
