import { useState, type FormEvent } from "react";
import { NumberField, SelectField, SolveFor, toNumber } from "../../../components/form/fields";
import { useTextValues, type EngFormProps } from "../formKit";

type Mode = "stress" | "strain" | "hooke" | "elongation";
type Section = "circle" | "rectangle" | "tube" | "area";
type HookeUnknown = "stress" | "strain" | "modulus";

const MODES: { value: Mode; label: string }[] = [
  { value: "stress", label: "Stress σ = F/A" }, { value: "strain", label: "Strain ε = ΔL/L₀" },
  { value: "hooke", label: "Hooke's law E = σ/ε" }, { value: "elongation", label: "Elongation ΔL" },
];
const SECTIONS: { value: Section; label: string }[] = [
  { value: "circle", label: "Solid round (diameter)" }, { value: "rectangle", label: "Rectangle (width × height)" },
  { value: "tube", label: "Round tube (outer and inner diameter)" }, { value: "area", label: "Known area" },
];
const HOOKE: { value: HookeUnknown; label: string }[] = [
  { value: "stress", label: "σ" }, { value: "strain", label: "ε" }, { value: "modulus", label: "E" },
];

export function StressStrainForm({ units, errorField, onRun, children }: EngFormProps) {
  const [mode, setMode] = useState<Mode>("stress");
  const [section, setSection] = useState<Section>("circle");
  const [unknown, setUnknown] = useState<HookeUnknown>("modulus");
  const [v, set] = useTextValues({
    force: "", area: "", diameter: "", width: "", height: "", outer_diameter: "", inner_diameter: "",
    original_length: "", delta_length: "", stress: "", strain: "", modulus: "",
  });
  const [u, setUnit] = useTextValues({
    force_unit: "kN", area_unit: "mm²", dimension_unit: "mm", length_unit: "mm", stress_unit: "MPa", modulus_unit: "GPa",
  });
  const bad = (key: string) => errorField === key;

  function submit(event: FormEvent) {
    event.preventDefault();
    const n = (key: keyof typeof v) => toNumber(v[key]);
    const body: Record<string, unknown> = { mode, ...u };
    if (mode === "stress" || mode === "elongation") {
      Object.assign(body, { force: n("force"), section });
      const dims = { circle: ["diameter"], rectangle: ["width", "height"], tube: ["outer_diameter", "inner_diameter"], area: ["area"] }[section];
      for (const key of dims) body[key] = n(key as keyof typeof v);
    }
    if (mode === "strain") Object.assign(body, { original_length: n("original_length"), delta_length: n("delta_length") });
    if (mode === "elongation") Object.assign(body, { original_length: n("original_length"), modulus: n("modulus") });
    if (mode === "hooke") for (const key of ["stress", "strain", "modulus"] as const) body[key] = key === unknown ? null : n(key);
    onRun(body);
  }

  const dimUnit = { unit: u.dimension_unit, units: units.length.units, onUnitChange: setUnit("dimension_unit") };
  const needsSection = mode === "stress" || mode === "elongation";

  return (
    <form onSubmit={submit} noValidate aria-label="Stress and strain" className="space-y-4">
      <SolveFor legend="Calculate" value={mode} onChange={setMode} options={MODES} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {needsSection && (
          <>
            <NumberField label="Axial force F" value={v.force} onChange={set("force")} placeholder="e.g. 10 (negative = compression)"
              unit={u.force_unit} units={units.force.units} onUnitChange={setUnit("force_unit")} invalid={bad("force")} />
            <SelectField label="Cross-section" value={section} onChange={setSection} options={SECTIONS} />
            {section === "circle" && <NumberField label="Diameter d" value={v.diameter} onChange={set("diameter")} placeholder="e.g. 10" {...dimUnit} invalid={bad("diameter")} />}
            {section === "rectangle" && (
              <>
                <NumberField label="Width b" value={v.width} onChange={set("width")} placeholder="e.g. 20" {...dimUnit} invalid={bad("width")} />
                <NumberField label="Height h" value={v.height} onChange={set("height")} placeholder="e.g. 30" unit={u.dimension_unit} invalid={bad("height")} />
              </>
            )}
            {section === "tube" && (
              <>
                <NumberField label="Outer diameter D" value={v.outer_diameter} onChange={set("outer_diameter")} placeholder="e.g. 60" {...dimUnit} invalid={bad("outer_diameter")} />
                <NumberField label="Inner diameter d" value={v.inner_diameter} onChange={set("inner_diameter")} placeholder="e.g. 50" unit={u.dimension_unit} invalid={bad("inner_diameter")} />
              </>
            )}
            {section === "area" && (
              <NumberField label="Area A" value={v.area} onChange={set("area")} placeholder="e.g. 78.5"
                unit={u.area_unit} units={units.area.units} onUnitChange={setUnit("area_unit")} invalid={bad("area")} />
            )}
          </>
        )}
        {mode === "stress" && (
          <SelectField label="Show stress in" value={u.stress_unit} onChange={setUnit("stress_unit")}
            options={units.stress.units.map((x) => ({ value: x.symbol, label: `${x.symbol} (${x.name})` }))} />
        )}
        {(mode === "strain" || mode === "elongation") && (
          <NumberField label="Original length L₀" value={v.original_length} onChange={set("original_length")} placeholder="e.g. 1000"
            unit={u.length_unit} units={units.length.units} onUnitChange={setUnit("length_unit")} invalid={bad("original_length")} />
        )}
        {mode === "strain" && (
          <NumberField label="Change in length ΔL" value={v.delta_length} onChange={set("delta_length")} placeholder="e.g. 0.5 (negative = shorter)"
            unit={u.length_unit} invalid={bad("delta_length")} />
        )}
        {mode === "elongation" && (
          <NumberField label="Young's modulus E" value={v.modulus} onChange={set("modulus")} placeholder="Value for your material"
            unit={u.modulus_unit} units={units.stress.units} onUnitChange={setUnit("modulus_unit")} invalid={bad("modulus")} />
        )}
      </div>
      {mode === "hooke" && (
        <>
          <SolveFor value={unknown} onChange={setUnknown} options={HOOKE} />
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <NumberField label="Stress σ" value={v.stress} onChange={set("stress")} placeholder="e.g. 250" disabled={unknown === "stress"}
              unit={u.stress_unit} units={units.stress.units} onUnitChange={setUnit("stress_unit")} invalid={bad("stress")} />
            <NumberField label="Strain ε" value={v.strain} onChange={set("strain")} placeholder="e.g. 0.00125" disabled={unknown === "strain"}
              invalid={bad("strain")} hint="Dimensionless (0.001 = 0.1 %)." />
            <NumberField label="Young's modulus E" value={v.modulus} onChange={set("modulus")} placeholder="e.g. 200" disabled={unknown === "modulus"}
              unit={u.modulus_unit} units={units.stress.units} onUnitChange={setUnit("modulus_unit")} invalid={bad("modulus")} />
          </div>
        </>
      )}
      {children}
    </form>
  );
}
