import { useState, type FormEvent } from "react";
import { NumberField, SelectField, SolveFor, toNumber } from "../../../components/form/fields";
import { useTextValues, type EngFormProps } from "../formKit";

type Mode = "newton" | "weight" | "kinematics";
type NewtonUnknown = "force" | "mass" | "acceleration";
type Known = "uat" | "uva" | "uvt";

const MODES: { value: Mode; label: string }[] = [
  { value: "newton", label: "Newton's 2nd law F = m·a" }, { value: "weight", label: "Weight W = m·g₀" },
  { value: "kinematics", label: "Constant-acceleration motion" },
];
const NEWTON: { value: NewtonUnknown; label: string }[] = [
  { value: "force", label: "F" }, { value: "mass", label: "m" }, { value: "acceleration", label: "a" },
];
const KNOWN: { value: Known; label: string }[] = [
  { value: "uat", label: "Initial velocity, acceleration and time" },
  { value: "uva", label: "Initial velocity, final velocity and acceleration" },
  { value: "uvt", label: "Initial velocity, final velocity and time" },
];

export function ForceMotionForm({ units, errorField, onRun, children }: EngFormProps) {
  const [mode, setMode] = useState<Mode>("newton");
  const [unknown, setUnknown] = useState<NewtonUnknown>("force");
  const [known, setKnown] = useState<Known>("uat");
  const [v, set] = useTextValues({ force: "", mass: "", acceleration: "", initial_velocity: "", final_velocity: "", time: "" });
  const [u, setUnit] = useTextValues({
    force_unit: "N", mass_unit: "kg", acceleration_unit: "m/s²", velocity_unit: "m/s", time_unit: "s", distance_unit: "m",
  });
  const bad = (key: string) => errorField === key;
  const n = (key: keyof typeof v) => toNumber(v[key]);

  function submit(event: FormEvent) {
    event.preventDefault();
    const body: Record<string, unknown> = { mode, ...u };
    if (mode === "newton") for (const key of ["force", "mass", "acceleration"] as const) body[key] = key === unknown ? null : n(key);
    if (mode === "weight") body.mass = n("mass");
    if (mode === "kinematics") {
      body.known = known;
      body.initial_velocity = n("initial_velocity");
      if (known !== "uat") body.final_velocity = n("final_velocity");
      if (known !== "uvt") body.acceleration = n("acceleration");
      if (known !== "uva") body.time = n("time");
    }
    onRun(body);
  }

  const force = (disabled = false) => (
    <NumberField label="Force F" value={v.force} onChange={set("force")} placeholder="e.g. 3000"
      disabled={disabled} unit={u.force_unit} units={units.force.units} onUnitChange={setUnit("force_unit")} invalid={bad("force")} />
  );
  const mass = (disabled = false) => (
    <NumberField label="Mass m" value={v.mass} onChange={set("mass")} placeholder="e.g. 1200" disabled={disabled}
      unit={u.mass_unit} units={units.mass.units} onUnitChange={setUnit("mass_unit")} invalid={bad("mass")} />
  );
  const acceleration = (disabled = false) => (
    <NumberField label="Acceleration a" value={v.acceleration} onChange={set("acceleration")} placeholder="e.g. 2.5 (negative = slowing)"
      disabled={disabled} unit={u.acceleration_unit} units={units.acceleration.units} onUnitChange={setUnit("acceleration_unit")} invalid={bad("acceleration")} />
  );

  return (
    <form onSubmit={submit} noValidate aria-label="Force and motion" className="space-y-4">
      <SolveFor legend="Calculate" value={mode} onChange={setMode} options={MODES} />
      {mode === "newton" && <SolveFor value={unknown} onChange={setUnknown} options={NEWTON} />}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
        {mode === "newton" && <>{force(unknown === "force")}{mass(unknown === "mass")}{acceleration(unknown === "acceleration")}</>}
        {mode === "weight" && (
          <>
            {mass()}
            <SelectField label="Show weight in" value={u.force_unit} onChange={setUnit("force_unit")}
              options={units.force.units.map((x) => ({ value: x.symbol, label: `${x.symbol} (${x.name})` }))} />
          </>
        )}
        {mode === "kinematics" && (
          <>
            <div className="sm:col-span-2"><SelectField label="Known values" value={known} onChange={setKnown} options={KNOWN} /></div>
            <NumberField label="Initial velocity u" value={v.initial_velocity} onChange={set("initial_velocity")} placeholder="e.g. 0"
              unit={u.velocity_unit} units={units.velocity.units} onUnitChange={setUnit("velocity_unit")} invalid={bad("initial_velocity")} />
            {known !== "uat" && (
              <NumberField label="Final velocity v" value={v.final_velocity} onChange={set("final_velocity")} placeholder="e.g. 0"
                unit={u.velocity_unit} invalid={bad("final_velocity")} />
            )}
            {known !== "uvt" && acceleration()}
            {known !== "uva" && (
              <NumberField label="Time t" value={v.time} onChange={set("time")} placeholder="e.g. 5"
                unit={u.time_unit} units={units.time.units} onUnitChange={setUnit("time_unit")} invalid={bad("time")} />
            )}
            <SelectField label="Show distance in" value={u.distance_unit} onChange={setUnit("distance_unit")}
              options={units.length.units.map((x) => ({ value: x.symbol, label: `${x.symbol} (${x.name})` }))} />
          </>
        )}
      </div>
      {children}
    </form>
  );
}
