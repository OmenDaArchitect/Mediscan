// Mirrors the MEDISCAN LAB API (backend/app/services/laboratory, backend/app/schemas/laboratory.py).
import type { ResultEnvelope } from "./api";
import type { CalculationDetails, UnitCatalogueOf, UnitInfo } from "./calculators";

export type { UnitInfo };

export type UnitCategoryKey =
  | "mass" | "volume" | "amount" | "length"
  | "molar_concentration" | "mass_concentration" | "pressure" | "temperature";

export type UnitCatalogue = UnitCatalogueOf<UnitCategoryKey>;

export type CalculatorId =
  | "solution-preparation" | "dilution" | "concentration-conversion"
  | "beer-lambert" | "replicate-statistics" | "unit-conversion";

export type LabDetails = CalculationDetails;

export type LabResult = ResultEnvelope<LabDetails>;

export function isLabResult(result: ResultEnvelope): result is LabResult {
  const details = result.details as Partial<LabDetails>;
  return result.module === "laboratory" && typeof details.formula === "string" && Array.isArray(details.steps);
}
