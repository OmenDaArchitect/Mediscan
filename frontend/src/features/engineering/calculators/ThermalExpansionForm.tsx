import { useState, type FormEvent } from "react";
import { NumberField, SelectField, SolveFor, toNumber } from "../../../components/form/fields";
import { useTextValues, type EngFormProps } from "../formKit";

type Mode = "linear" | "volume" | "coefficient";
type TempInput = "difference" | "two";

const MODES: { value: Mode; label: string }[] = [
  { value: "linear", label: "Length change ΔL = α·L₀·ΔT" }, { value: "volume", label: "Volume change ΔV ≈ 3α·V₀·ΔT" },
  { value: "coefficient", label: "Coefficient α from a measurement" },
];
const TEMP: { value: TempInput; label: string }[] = [
  { value: "difference", label: "Temperature change ΔT" }, { value: "two", label: "Start and end temperatures" },
];

export function ThermalExpansionForm({ units, errorField, onRun, children }: EngFormProps) {
  const [mode, setMode] = useState<Mode>("linear");
  const [tempInput, setTempInput] = useState<TempInput>("difference");
  const [v, set] = useTextValues({ alpha: "", original_length: "", delta_length: "", original_volume: "", delta_t: "", t1: "", t2: "" });
  const [u, setUnit] = useTextValues({
    alpha_unit: "10⁻⁶/K", length_unit: "mm", result_length_unit: "mm", volume_unit: "cm³", delta_t_unit: "K", temperature_unit: "°C",
  });
  const bad = (key: string) => errorField === key;
  const n = (key: keyof typeof v) => toNumber(v[key]);

  function submit(event: FormEvent) {
    event.preventDefault();
    const body: Record<string, unknown> = { mode, ...u };
    if (tempInput === "difference") body.delta_t = n("delta_t");
    else Object.assign(body, { t1: n("t1"), t2: n("t2") });
    if (mode !== "coefficient") body.alpha = n("alpha");
    if (mode === "volume") body.original_volume = n("original_volume");
    else body.original_length = n("original_length");
    if (mode === "coefficient") body.delta_length = n("delta_length");
    onRun(body);
  }

  return (
    <form onSubmit={submit} noValidate aria-label="Thermal expansion" className="space-y-4">
      <SolveFor legend="Calculate" value={mode} onChange={setMode} options={MODES} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {mode !== "coefficient" && (
          <NumberField label="Expansion coefficient α" value={v.alpha} onChange={set("alpha")} placeholder="Value for your material"
            unit={u.alpha_unit} units={units.expansion_coefficient.units} onUnitChange={setUnit("alpha_unit")} invalid={bad("alpha")}
            hint="Mean linear coefficient over your temperature range." />
        )}
        {mode === "volume" ? (
          <NumberField label="Original volume V₀" value={v.original_volume} onChange={set("original_volume")} placeholder="e.g. 1000"
            unit={u.volume_unit} units={units.volume.units} onUnitChange={setUnit("volume_unit")} invalid={bad("original_volume")} />
        ) : (
          <NumberField label="Original length L₀" value={v.original_length} onChange={set("original_length")} placeholder="e.g. 1000"
            unit={u.length_unit} units={units.length.units} onUnitChange={setUnit("length_unit")} invalid={bad("original_length")} />
        )}
        {mode === "coefficient" && (
          <NumberField label="Measured change in length ΔL" value={v.delta_length} onChange={set("delta_length")} placeholder="e.g. 0.6"
            unit={u.result_length_unit} units={units.length.units} onUnitChange={setUnit("result_length_unit")} invalid={bad("delta_length")} />
        )}
      </div>
      <SolveFor legend="Temperature given as" value={tempInput} onChange={setTempInput} options={TEMP} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {tempInput === "difference" ? (
          <NumberField label="Temperature change ΔT" value={v.delta_t} onChange={set("delta_t")} placeholder="e.g. 50 (negative = cooling)"
            unit={u.delta_t_unit} units={units.temperature_difference.units} onUnitChange={setUnit("delta_t_unit")} invalid={bad("delta_t")} />
        ) : (
          <>
            <NumberField label="Start temperature T₁" value={v.t1} onChange={set("t1")} placeholder="e.g. 20"
              unit={u.temperature_unit} units={units.temperature.units} onUnitChange={setUnit("temperature_unit")} invalid={bad("t1")} />
            <NumberField label="End temperature T₂" value={v.t2} onChange={set("t2")} placeholder="e.g. 70" unit={u.temperature_unit} invalid={bad("t2")} />
          </>
        )}
        {mode === "linear" && (
          <SelectField label="Show ΔL in" value={u.result_length_unit} onChange={setUnit("result_length_unit")}
            options={units.length.units.map((x) => ({ value: x.symbol, label: `${x.symbol} (${x.name})` }))} />
        )}
      </div>
      {children}
    </form>
  );
}
