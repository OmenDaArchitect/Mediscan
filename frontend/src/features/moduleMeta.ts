// Presentation-only details for each module (icon, colour, route).
// Scientific descriptions come from the backend catalogue, not from here.
import { Atom, Cog, FlaskConical, HeartPulse, type LucideIcon } from "lucide-react";
import type { ModuleId } from "../types/api";

export interface ModuleMeta {
  id: ModuleId;
  shortName: string;
  path: string;
  icon: LucideIcon;
  /** Tailwind classes for the module's small accent elements. */
  accent: { text: string; bg: string; ring: string; bar: string };
}

export const MODULE_ORDER: ModuleId[] = ["health", "chemistry", "laboratory", "engineering"];

export const MODULE_META: Record<ModuleId, ModuleMeta> = {
  health: {
    id: "health",
    shortName: "Health",
    path: "/modules/health",
    icon: HeartPulse,
    accent: { text: "text-mod-health", bg: "bg-mod-health/10", ring: "ring-mod-health/25", bar: "bg-mod-health" },
  },
  chemistry: {
    id: "chemistry",
    shortName: "Chem",
    path: "/modules/chemistry",
    icon: Atom,
    accent: { text: "text-mod-chemistry", bg: "bg-mod-chemistry/10", ring: "ring-mod-chemistry/25", bar: "bg-mod-chemistry" },
  },
  laboratory: {
    id: "laboratory",
    shortName: "Lab",
    path: "/modules/laboratory",
    icon: FlaskConical,
    accent: { text: "text-mod-laboratory", bg: "bg-mod-laboratory/10", ring: "ring-mod-laboratory/25", bar: "bg-mod-laboratory" },
  },
  engineering: {
    id: "engineering",
    shortName: "Engineer",
    path: "/modules/engineering",
    icon: Cog,
    accent: { text: "text-mod-engineering", bg: "bg-mod-engineering/10", ring: "ring-mod-engineering/25", bar: "bg-mod-engineering" },
  },
};

export const isModuleId = (value: string | undefined): value is ModuleId =>
  value !== undefined && (MODULE_ORDER as string[]).includes(value);
