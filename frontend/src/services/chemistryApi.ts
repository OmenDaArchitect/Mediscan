import type { ChemistryResult } from "../types/chemistry";
import { apiPost } from "./apiClient";

/** Validates the SMILES, calculates descriptors on the server and saves the result to history. */
export const analyzeSmiles = (smiles: string, name?: string) =>
  apiPost<ChemistryResult>("/api/chemistry/analyze", { smiles, name: name?.trim() || null });
