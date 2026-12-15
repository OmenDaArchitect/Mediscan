// Mirrors the MEDISCAN ENGINEER API (backend/app/services/engineering, backend/app/schemas/engineering.py).
import type { ResultEnvelope } from "./api";
import type { CalculationDetails, UnitCatalogueOf } from "./calculators";

export type EngUnitCategoryKey =
  | "force" | "stress" | "energy" | "power" | "torque" | "length" | "area" | "volume" | "mass" | "time"
  | "velocity" | "acceleration" | "angular_velocity" | "density" | "temperature"
  | "temperature_difference" | "expansion_coefficient";

export type EngUnitCatalogue = UnitCatalogueOf<EngUnitCategoryKey>;

export type EngCalculatorId =
  | "stress-strain" | "force-motion" | "work-power-torque" | "thermal-expansion" | "unit-conversion";

// ---- Material catalogue (backend/app/repositories/materials_repository.py)
export interface MaterialPropertyDef {
  key: string;
  label: string;
  unit: string; // "1" means dimensionless
}

export interface MaterialSource {
  id: string;
  title: string;
  publisher: string;
  edition: string;
  year: number;
  url: string | null;
  licence: string;
  notes: string | null;
}

export interface MaterialsStatus {
  status: "awaiting_verified_data" | "available";
  message: string | null;
  material_count: number;
  categories: string[];
  bases: string[];
  properties: MaterialPropertyDef[];
  sources: MaterialSource[];
}

export interface MaterialValue {
  value: number;
  unit: string;
  basis: string;
  temperature_c: number;
  source_id: string;
  table_page: string;
  notes: string | null;
}

export interface Material {
  id: string;
  name: string;
  designation: string;
  category: string;
  condition: string | null;
  form: string | null;
  notes: string | null;
  properties: Record<string, MaterialValue>;
}

export type MaterialComparisonDetails = CalculationDetails & {
  calculator: "material_comparison";
  materials: Material[];
  properties: MaterialPropertyDef[];
};

export function isMaterialComparison(result: ResultEnvelope): result is ResultEnvelope<MaterialComparisonDetails> {
  const details = result.details as Partial<MaterialComparisonDetails>;
  return result.module === "engineering" && details.calculator === "material_comparison"
    && Array.isArray(details.materials) && Array.isArray(details.properties);
}
