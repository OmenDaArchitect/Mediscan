import { useState, type FormEvent } from "react";
import { NumberField, SelectField, SolveFor, toNumber } from "../../../components/form/fields";
import { useTextValues, type EngFormProps } from "../formKit";

type Mode = "work" | "kinetic_energy" | "potential_energy" | "power_from_work" | "power_from_force" | "torque" | "rotational_power";

const MODES: { value: Mode; label: string }[] = [
  { value: "work", label: "Work W = F·d·cos θ" }, { value: "kinetic_energy", label: "Kinetic energy" },
  { value: "potential_energy", label: "Potential energy" }, { value: "power_from_work", label: "Power P = W/t" },
  { value: "power_from_force", label: "Power P = F·v" }, { value: "torque", label: "Torque τ = F·r·sin θ" },
  { value: "rotational_power", label: "Rotational power P = τ·ω" },
];

// Which inputs each mode needs (keys of the text state below).
const FIELDS: Record<Mode, string[]> = {
  work: ["force", "distance", "angle"],
  kinetic_energy: ["mass", "velocity"],
  potential_energy: ["mass", "height"],
  power_from_work: ["work", "time"],
  power_from_force: ["force", "velocity"],
  torque: ["force", "radius", "angle"],
  rotational_power: ["torque", "angular_velocity"],
};
const OUTPUT: Record<Mode, "energy" | "power" | "torque"> = {
  work: "energy", kinetic_energy: "energy", potential_energy: "energy",
  power_from_work: "power", power_from_force: "power", torque: "torque", rotational_power: "power",
};

export function WorkPowerTorqueForm({ units, errorField, onRun, children }: EngFormProps) {
  const [mode, setMode] = useState<Mode>("work");
  const [v, set] = useTextValues({
    force: "", distance: "", angle: "", mass: "", velocity: "", height: "", work: "", time: "", radius: "", torque: "", angular_velocity: "",
  });
  const [u, setUnit] = useTextValues({
    force_unit: "N", distance_unit: "m", mass_unit: "kg", velocity_unit: "m/s", time_unit: "s",
    torque_unit: "N·m", angular_velocity_unit: "rpm", energy_unit: "J", power_unit: "W",
  });
  const fields = FIELDS[mode];
  const output = OUTPUT[mode];
  const bad = (key: string) => errorField === key;

  function submit(event: FormEvent) {
    event.preventDefault();
    const body: Record<string, unknown> = { mode, ...u };
    for (const key of fields) body[key] = toNumber(v[key as keyof typeof v]);
    onRun(body);
  }

  const lengthUnits = { unit: u.distance_unit, units: units.length.units, onUnitChange: setUnit("distance_unit") };
  const outputCategory = units[output];
  const outputKey = `${output}_unit` as "energy_unit" | "power_unit" | "torque_unit";

  return (
    <form onSubmit={submit} noValidate aria-label="Work, energy, power and torque" className="space-y-4">
      <SolveFor legend="Calculate" value={mode} onChange={setMode} options={MODES} />
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {fields.includes("force") && (
          <NumberField label="Force F" value={v.force} onChange={set("force")} placeholder="e.g. 100"
            unit={u.force_unit} units={units.force.units} onUnitChange={setUnit("force_unit")} invalid={bad("force")} />
        )}
        {fields.includes("distance") && <NumberField label="Distance d" value={v.distance} onChange={set("distance")} placeholder="e.g. 10" {...lengthUnits} invalid={bad("distance")} />}
        {fields.includes("radius") && <NumberField label="Lever arm r" value={v.radius} onChange={set("radius")} placeholder="e.g. 0.3" {...lengthUnits} invalid={bad("radius")} />}
        {fields.includes("angle") && (
          <NumberField label="Angle θ" value={v.angle} onChange={set("angle")} unit="°" invalid={bad("angle")}
            placeholder={mode === "work" ? "0 if empty" : "90 if empty"}
            hint={mode === "work" ? "Between the force and the direction of motion, 0–180°." : "Between the force and the lever arm, 0–180°."} />
        )}
        {fields.includes("mass") && (
          <NumberField label="Mass m" value={v.mass} onChange={set("mass")} placeholder="e.g. 1000"
            unit={u.mass_unit} units={units.mass.units} onUnitChange={setUnit("mass_unit")} invalid={bad("mass")} />
        )}
        {fields.includes("velocity") && (
          <NumberField label="Speed v" value={v.velocity} onChange={set("velocity")} placeholder="e.g. 20"
            unit={u.velocity_unit} units={units.velocity.units} onUnitChange={setUnit("velocity_unit")} invalid={bad("velocity")} />
        )}
        {fields.includes("height") && (
          <NumberField label="Height h" value={v.height} onChange={set("height")} placeholder="e.g. 5" {...lengthUnits} invalid={bad("height")}
            hint="Above a reference level you choose; negative if below it." />
        )}
        {fields.includes("work") && (
          <NumberField label="Work W" value={v.work} onChange={set("work")} placeholder="e.g. 1000"
            unit={u.energy_unit} units={units.energy.units} onUnitChange={setUnit("energy_unit")} invalid={bad("work")} />
        )}
        {fields.includes("time") && (
          <NumberField label="Time t" value={v.time} onChange={set("time")} placeholder="e.g. 4"
            unit={u.time_unit} units={units.time.units} onUnitChange={setUnit("time_unit")} invalid={bad("time")} />
        )}
        {fields.includes("torque") && (
          <NumberField label="Torque τ" value={v.torque} onChange={set("torque")} placeholder="e.g. 15"
            unit={u.torque_unit} units={units.torque.units} onUnitChange={setUnit("torque_unit")} invalid={bad("torque")} />
        )}
        {fields.includes("angular_velocity") && (
          <NumberField label="Rotational speed" value={v.angular_velocity} onChange={set("angular_velocity")} placeholder="e.g. 3000"
            unit={u.angular_velocity_unit} units={units.angular_velocity.units} onUnitChange={setUnit("angular_velocity_unit")} invalid={bad("angular_velocity")} />
        )}
        <SelectField label={`Show ${output} in`} value={u[outputKey]} onChange={setUnit(outputKey)}
          options={outputCategory.units.map((x) => ({ value: x.symbol, label: `${x.symbol} (${x.name})` }))} />
      </div>
      {children}
    </form>
  );
}
