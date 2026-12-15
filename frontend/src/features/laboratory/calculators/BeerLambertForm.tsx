import { useState, type FormEvent } from "react";
import { NumberField, SolveFor, toNumber, type CalculatorFormProps } from "../fields";

type Unknown = "absorbance" | "epsilon" | "path_length" | "concentration";
const SOLVE_OPTIONS: { value: Unknown; label: string }[] = [
  { value: "absorbance", label: "A" }, { value: "epsilon", label: "ε" },
  { value: "path_length", label: "l" }, { value: "concentration", label: "c" },
];
const PATH_UNITS = [{ symbol: "cm", name: "centimetre" }, { symbol: "mm", name: "millimetre" }];

export function BeerLambertForm({ units, errorField, onRun, children }: CalculatorFormProps) {
  const [unknown, setUnknown] = useState<Unknown>("concentration");
  const [values, setValues] = useState<Record<Unknown, string>>({ absorbance: "", epsilon: "", path_length: "1", concentration: "" });
  const [pathUnit, setPathUnit] = useState("cm");
  const [concentrationUnit, setConcentrationUnit] = useState("mol/L");
  const set = (key: Unknown) => (text: string) => setValues((v) => ({ ...v, [key]: text }));

  function submit(event: FormEvent) {
    event.preventDefault();
    const body: Record<string, unknown> = { path_length_unit: pathUnit, concentration_unit: concentrationUnit };
    for (const key of Object.keys(values) as Unknown[]) body[key] = key === unknown ? null : toNumber(values[key]);
    onRun(body);
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Beer–Lambert law" className="space-y-4">
      <SolveFor value={unknown} onChange={setUnknown} options={SOLVE_OPTIONS} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <NumberField label="Absorbance A" value={values.absorbance} onChange={set("absorbance")} placeholder="e.g. 0.5"
          disabled={unknown === "absorbance"} invalid={errorField === "absorbance"} hint="Blank-corrected, dimensionless." />
        <NumberField label="Molar absorption coefficient ε" value={values.epsilon} onChange={set("epsilon")} placeholder="e.g. 6220"
          unit="L·mol⁻¹·cm⁻¹" disabled={unknown === "epsilon"} invalid={errorField === "epsilon"} />
        <NumberField label="Path length l" value={values.path_length} onChange={set("path_length")} placeholder="1"
          unit={pathUnit} units={PATH_UNITS} onUnitChange={setPathUnit} disabled={unknown === "path_length"} invalid={errorField === "path_length"} />
        <NumberField label="Concentration c" value={values.concentration} onChange={set("concentration")} placeholder="e.g. 0.0001"
          unit={concentrationUnit} units={units.molar_concentration.units} onUnitChange={setConcentrationUnit}
          disabled={unknown === "concentration"} invalid={errorField === "concentration"} />
      </div>
      {children}
    </form>
  );
}
