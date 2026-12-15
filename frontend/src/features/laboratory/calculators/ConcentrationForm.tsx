import { useState, type FormEvent } from "react";
import { NumberField, SelectField, toNumber, type CalculatorFormProps } from "../fields";

type Quantity = "molarity" | "molality" | "mass_concentration" | "percent_wv" | "percent_ww";

// Same definitions as backend/app/services/laboratory/concentration.py
const QUANTITIES: Record<Quantity, { label: string; unit: string; basis: "volume" | "mass"; mole: boolean }> = {
  molarity: { label: "Molarity (mol solute / L solution)", unit: "mol/L", basis: "volume", mole: true },
  molality: { label: "Molality (mol solute / kg solvent)", unit: "mol/kg", basis: "mass", mole: true },
  mass_concentration: { label: "Mass concentration (g solute / L solution)", unit: "g/L", basis: "volume", mole: false },
  percent_wv: { label: "% w/v (g solute / 100 mL solution)", unit: "% w/v", basis: "volume", mole: false },
  percent_ww: { label: "% w/w (g solute / 100 g solution)", unit: "% w/w", basis: "mass", mole: false },
};
const OPTIONS = (Object.keys(QUANTITIES) as Quantity[]).map((value) => ({ value, label: QUANTITIES[value].label }));

/** Molar mass is needed when moles and grams are mixed, and always for molality. */
export const needsMolarMass = (a: Quantity, b: Quantity) =>
  QUANTITIES[a].mole !== QUANTITIES[b].mole || a === "molality" || b === "molality";
/** Density is needed between a volume-based and a mass-based quantity. */
export const needsDensity = (a: Quantity, b: Quantity) => QUANTITIES[a].basis !== QUANTITIES[b].basis;

export function ConcentrationForm({ errorField, onRun, children }: CalculatorFormProps) {
  const [from, setFrom] = useState<Quantity>("percent_wv");
  const [to, setTo] = useState<Quantity>("molarity");
  const [value, setValue] = useState("");
  const [molarMass, setMolarMass] = useState("");
  const [density, setDensity] = useState("");
  const showMolarMass = needsMolarMass(from, to);
  const showDensity = needsDensity(from, to);

  function submit(event: FormEvent) {
    event.preventDefault();
    onRun({
      value: toNumber(value), from_quantity: from, to_quantity: to,
      molar_mass: showMolarMass ? toNumber(molarMass) : null,
      density: showDensity ? toNumber(density) : null,
    });
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Concentration conversion" className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <SelectField label="Convert from" value={from} onChange={setFrom} options={OPTIONS} />
        <SelectField label="Convert to" value={to} onChange={setTo} options={OPTIONS} />
        <NumberField label="Value" value={value} onChange={setValue} placeholder="e.g. 0.9" unit={QUANTITIES[from].unit}
          invalid={errorField === "value" || errorField === "to_quantity"} />
        {showMolarMass && (
          <NumberField label="Molar mass of solute" value={molarMass} onChange={setMolarMass} placeholder="e.g. 58.44"
            unit="g/mol" invalid={errorField === "molar_mass"} />
        )}
        {showDensity && (
          <NumberField label="Solution density" value={density} onChange={setDensity} placeholder="e.g. 1.19"
            unit="g/mL" invalid={errorField === "density"} hint="Density of the solution, not the pure solvent." />
        )}
      </div>
      <p className="text-xs text-ink-subtle">
        Needed for this conversion: {[showMolarMass && "molar mass", showDensity && "solution density"].filter(Boolean).join(" and ") || "no extra data"}.
      </p>
      {children}
    </form>
  );
}
