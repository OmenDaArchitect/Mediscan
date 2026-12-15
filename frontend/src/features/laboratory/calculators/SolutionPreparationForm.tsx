import { useState, type FormEvent } from "react";
import { NumberField, SelectField, toNumber, type CalculatorFormProps } from "../fields";

export function SolutionPreparationForm({ units, errorField, onRun, children }: CalculatorFormProps) {
  const [concentration, setConcentration] = useState("");
  const [concentrationUnit, setConcentrationUnit] = useState("mol/L");
  const [volume, setVolume] = useState("");
  const [volumeUnit, setVolumeUnit] = useState("mL");
  const [molarMass, setMolarMass] = useState("");
  const [purity, setPurity] = useState("");
  const [massUnit, setMassUnit] = useState("g");

  function submit(event: FormEvent) {
    event.preventDefault();
    onRun({
      concentration: toNumber(concentration), concentration_unit: concentrationUnit,
      volume: toNumber(volume), volume_unit: volumeUnit,
      molar_mass: toNumber(molarMass), purity_percent: toNumber(purity), output_mass_unit: massUnit,
    });
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Solution preparation" className="space-y-4">
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        <NumberField label="Target concentration" value={concentration} onChange={setConcentration} placeholder="e.g. 0.1"
          unit={concentrationUnit} units={units.molar_concentration.units} onUnitChange={setConcentrationUnit} invalid={errorField === "concentration"} />
        <NumberField label="Final volume" value={volume} onChange={setVolume} placeholder="e.g. 250"
          unit={volumeUnit} units={units.volume.units} onUnitChange={setVolumeUnit} invalid={errorField === "volume"} />
        <NumberField label="Molar mass" value={molarMass} onChange={setMolarMass} placeholder="e.g. 58.44" unit="g/mol"
          invalid={errorField === "molar_mass"} hint="Of the exact form you weigh, including any water of hydration." />
        <NumberField label="Purity (optional)" value={purity} onChange={setPurity} placeholder="100" unit="%"
          invalid={errorField === "purity_percent"} hint="Leave empty for 100 %." />
        <SelectField label="Show mass in" value={massUnit} onChange={setMassUnit}
          options={units.mass.units.map((u) => ({ value: u.symbol, label: `${u.symbol} (${u.name})` }))} />
      </div>
      {children}
    </form>
  );
}
