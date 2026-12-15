import { useState, type FormEvent } from "react";
import { NumberField, SolveFor, toNumber, type CalculatorFormProps } from "../fields";

type Unknown = "c1" | "v1" | "c2" | "v2";
const SOLVE_OPTIONS: { value: Unknown; label: string }[] = [
  { value: "c1", label: "C₁" }, { value: "v1", label: "V₁" }, { value: "c2", label: "C₂" }, { value: "v2", label: "V₂" },
];

export function DilutionForm({ units, errorField, onRun, children }: CalculatorFormProps) {
  const [unknown, setUnknown] = useState<Unknown>("v1");
  const [values, setValues] = useState<Record<Unknown, string>>({ c1: "", v1: "", c2: "", v2: "" });
  const [unitOf, setUnitOf] = useState<Record<Unknown, string>>({ c1: "mol/L", v1: "mL", c2: "mol/L", v2: "mL" });
  // C₁ and C₂ may be molar OR mass concentrations (the server checks they are the same kind).
  const concentrationUnits = [...units.molar_concentration.units, ...units.mass_concentration.units];

  const set = (key: Unknown) => (text: string) => setValues((v) => ({ ...v, [key]: text }));
  const setUnit = (key: Unknown) => (unit: string) => setUnitOf((u) => ({ ...u, [key]: unit }));

  function submit(event: FormEvent) {
    event.preventDefault();
    const body: Record<string, unknown> = {};
    for (const key of ["c1", "v1", "c2", "v2"] as Unknown[]) {
      body[key] = key === unknown ? null : toNumber(values[key]);
      body[`${key}_unit`] = unitOf[key];
    }
    onRun(body);
  }

  const field = (key: Unknown, label: string, placeholder: string, isConcentration: boolean) => (
    <NumberField label={label} value={values[key]} onChange={set(key)} placeholder={placeholder}
      disabled={unknown === key} unit={unitOf[key]} onUnitChange={setUnit(key)}
      units={isConcentration ? concentrationUnits : units.volume.units} invalid={errorField === key} />
  );

  return (
    <form onSubmit={submit} noValidate aria-label="Dilution" className="space-y-4">
      <SolveFor value={unknown} onChange={setUnknown} options={SOLVE_OPTIONS} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {field("c1", "Stock concentration C₁", "e.g. 1", true)}
        {field("v1", "Stock volume V₁", "e.g. 10", false)}
        {field("c2", "Final concentration C₂", "e.g. 0.1", true)}
        {field("v2", "Final volume V₂", "e.g. 100", false)}
      </div>
      {children}
    </form>
  );
}
