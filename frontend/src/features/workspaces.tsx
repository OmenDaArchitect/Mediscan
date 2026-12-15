// The interactive analysis workspace of each module, shown on its module page.
// A module without an entry shows a "not available yet" notice instead.
import type { ComponentType } from "react";
import type { ModuleId } from "../types/api";
import { ChemistryWorkspace } from "./chemistry/ChemistryWorkspace";
import { EngineeringWorkspace } from "./engineering/EngineeringWorkspace";
import { HealthWorkspace } from "./health/HealthWorkspace";
import { LaboratoryWorkspace } from "./laboratory/LaboratoryWorkspace";

export const MODULE_WORKSPACES: Partial<Record<ModuleId, ComponentType>> = {
  health: HealthWorkspace,
  chemistry: ChemistryWorkspace,
  laboratory: LaboratoryWorkspace,
  engineering: EngineeringWorkspace,
};
