// Module-specific visuals shown inside a ResultView (for example a molecule drawing).
// Each module registers a component that reads its own `result.details`.
// Modules without an entry simply show the shared result layout.
import type { ComponentType } from "react";
import type { ModuleId, ResultEnvelope } from "../types/api";
import { StructureAndLipinski } from "./chemistry/StructureAndLipinski";
import { EngineeringExtras } from "./engineering/EngineeringExtras";
import { HealthExtras } from "./health/HealthExtras";
import { LabSteps } from "./laboratory/LabSteps";

export type ResultExtra = ComponentType<{ result: ResultEnvelope }>;

export const RESULT_EXTRAS: Partial<Record<ModuleId, ResultExtra>> = {
  health: HealthExtras,
  chemistry: StructureAndLipinski,
  laboratory: LabSteps,
  engineering: EngineeringExtras,
};
