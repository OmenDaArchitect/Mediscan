// Types shared by the calculator modules (LAB, ENGINEER).
import type { ResultEnvelope } from "./api";

export interface UnitInfo {
  symbol: string;
  name: string;
}

/** Unit lists per category, as returned by a module's `/units` endpoint. */
export type UnitCatalogueOf<K extends string> = Record<K, { label: string; base: string; units: UnitInfo[] }>;

/** `details` of every calculator result: the formula and each substituted step. */
export type CalculationDetails = {
  calculator: string;
  formula: string;
  steps: string[];
};

export function hasCalculationSteps(result: ResultEnvelope): result is ResultEnvelope<CalculationDetails> {
  const details = result.details as Partial<CalculationDetails>;
  return typeof details.formula === "string" && Array.isArray(details.steps);
}
