// Mirrors `details` of a chemistry ResultEnvelope (backend/app/services/chemistry/service.py).
import type { ResultEnvelope } from "./api";

export interface LipinskiRule {
  key: string;
  label: string;
  value: number;
  limit: number;
  unit: string | null;
  passed: boolean;
}

// A `type` (not an `interface`) so it fits the generic Record<string, unknown> details slot.
export type ChemistryDetails = {
  input_smiles: string;
  canonical_smiles: string;
  structure_svg: string;
  lipinski: { violations: number; passes: boolean; rules: LipinskiRule[] };
};

export type ChemistryResult = ResultEnvelope<ChemistryDetails>;

/** True when a result carries chemistry details (guards older or foreign records). */
export function isChemistryResult(result: ResultEnvelope): result is ChemistryResult {
  const details = result.details as Partial<ChemistryDetails>;
  return result.module === "chemistry" && typeof details.structure_svg === "string" && Boolean(details.lipinski);
}
