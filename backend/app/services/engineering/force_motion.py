"""Force and motion (Newtonian mechanics, straight-line motion).

    Newton's second law:  F = m·a            (solve for any one)
    Weight:               W = m·g₀           (g₀ = 9.806 65 m/s², standard gravity)
    Constant acceleration (only modes with a single solution):
        u, a, t → v = u + a·t,            s = u·t + ½·a·t²
        u, v, a → t = (v − u) / a,        s = (v² − u²) / (2a)
        u, v, t → a = (v − u) / t,        s = (u + v)·t / 2
"""

from typing import Literal

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import exactly_one_unknown, fmt, number, positive, q, rounded
from app.services.engineering.common import eng_result
from app.services.engineering.units import G0, from_si, to_si

Mode = Literal["newton", "weight", "kinematics"]
KinematicsKnown = Literal["uat", "uva", "uvt"]

ASSUMPTIONS = [
    "Newtonian mechanics: speeds far below the speed of light; the body is treated as a point mass.",
    "Straight-line motion; values along the direction of motion are positive, opposite values negative.",
]


def force_motion(
    mode: Mode,
    *,
    force: float | None = None, force_unit: str = "N",
    mass: float | None = None, mass_unit: str = "kg",
    acceleration: float | None = None, acceleration_unit: str = "m/s²",
    known: KinematicsKnown = "uat",
    initial_velocity: float | None = None, final_velocity: float | None = None, velocity_unit: str = "m/s",
    time: float | None = None, time_unit: str = "s", distance_unit: str = "m",
) -> ResultEnvelope:
    if mode == "newton":
        labels = {"force": "Force F", "mass": "Mass m", "acceleration": "Acceleration a"}
        unknown = exactly_one_unknown({"force": force, "mass": mass, "acceleration": acceleration}, labels)
        if unknown == "force":
            m = to_si(positive(mass, field="mass", label="Mass"), "mass", mass_unit, field="mass_unit")
            a = to_si(number(acceleration, field="acceleration", label="Acceleration"), "acceleration", acceleration_unit, field="acceleration_unit")
            f = m * a
            steps = [f"F = m·a = {fmt(m)} kg × {fmt(a)} m/s² = {q(f, 'N')}"]
            answer, unit = from_si(f, "force", force_unit, field="force_unit"), force_unit
        elif unknown == "acceleration":
            m = to_si(positive(mass, field="mass", label="Mass"), "mass", mass_unit, field="mass_unit")
            f = to_si(number(force, field="force", label="Force"), "force", force_unit, field="force_unit")
            a = f / m
            steps = [f"a = F / m = {fmt(f)} N / {fmt(m)} kg = {q(a, 'm/s²')}"]
            answer, unit = from_si(a, "acceleration", acceleration_unit, field="acceleration_unit"), acceleration_unit
        else:
            f = to_si(number(force, field="force", label="Force"), "force", force_unit, field="force_unit")
            a = to_si(number(acceleration, field="acceleration", label="Acceleration"), "acceleration", acceleration_unit, field="acceleration_unit")
            if f == 0 or a == 0 or (f > 0) != (a > 0):
                raise InputValidationError("Force and acceleration must both be non-zero and in the same direction to give a positive mass.", field="acceleration")
            m = f / a
            steps = [f"m = F / a = {fmt(f)} N / {fmt(a)} m/s² = {q(m, 'kg')}"]
            answer, unit = from_si(m, "mass", mass_unit, field="mass_unit"), mass_unit
        steps.insert(0, "Convert to SI units (N, kg, m/s²) and rearrange F = m·a.")
        entered = {"force": (force, force_unit), "mass": (mass, mass_unit), "acceleration": (acceleration, acceleration_unit)}
        return eng_result(
            calculator="force_motion", title="Newton's second law", formula="F = m · a",
            summary=f"{labels[unknown]} = {q(answer, unit)}.", steps=steps,
            inputs=[Metric(key=k, label=labels[k], value=v, unit=u) for k, (v, u) in entered.items() if k != unknown and v is not None],
            outputs=[Metric(key=unknown, label=labels[unknown], value=rounded(answer), unit=unit)],
            assumptions=ASSUMPTIONS + ["F is the net (resultant) force acting on the body."],
            extra_details={"mode": mode},
        )

    if mode == "weight":
        m_value = positive(mass, field="mass", label="Mass")
        m = to_si(m_value, "mass", mass_unit, field="mass_unit")
        w = m * G0
        answer = from_si(w, "force", force_unit, field="force_unit")
        return eng_result(
            calculator="force_motion", title="Weight", formula="W = m · g₀",
            summary=f"Weight W = {q(answer, force_unit)} for a mass of {q(m_value, mass_unit)} under standard gravity.",
            steps=[f"W = m·g₀ = {fmt(m)} kg × 9.80665 m/s² = {q(w, 'N')}"],
            inputs=[Metric(key="mass", label="Mass m", value=m_value, unit=mass_unit)],
            outputs=[Metric(key="weight", label="Weight W", value=rounded(answer), unit=force_unit)],
            assumptions=ASSUMPTIONS[:1] + ["Standard gravity g₀ = 9.806 65 m/s² (exact by definition); local gravity varies by about ±0.3 %."],
            extra_details={"mode": mode},
        )

    if mode != "kinematics":
        raise InputValidationError(f"Unknown mode '{mode}'.", field="mode")

    def vel(value: float | None, field: str, label: str) -> float:
        return to_si(number(value, field=field, label=label), "velocity", velocity_unit, field="velocity_unit")

    u = vel(initial_velocity, "initial_velocity", "Initial velocity u")
    steps = ["Convert to SI units (m/s, m/s², s)."]
    if known == "uat":
        a = to_si(number(acceleration, field="acceleration", label="Acceleration a"), "acceleration", acceleration_unit, field="acceleration_unit")
        t = to_si(positive(time, field="time", label="Time t"), "time", time_unit, field="time_unit")
        v = u + a * t
        s = u * t + 0.5 * a * t**2
        steps += [f"v = u + a·t = {fmt(u)} + {fmt(a)} × {fmt(t)} = {q(v, 'm/s')}",
                  f"s = u·t + ½·a·t² = {fmt(u)} × {fmt(t)} + 0.5 × {fmt(a)} × {fmt(t)}² = {q(s, 'm')}"]
        solved = {"final_velocity": v, "displacement": s}
    elif known == "uva":
        v = vel(final_velocity, "final_velocity", "Final velocity v")
        a = to_si(number(acceleration, field="acceleration", label="Acceleration a"), "acceleration", acceleration_unit, field="acceleration_unit")
        if a == 0:
            raise InputValidationError("Acceleration must not be zero when solving for time (the velocity would never change).", field="acceleration")
        t = (v - u) / a
        if t <= 0:
            raise InputValidationError("With these values the time would be zero or negative: the acceleration does not take u to v. Check the signs.", field="acceleration")
        s = (v**2 - u**2) / (2 * a)
        steps += [f"t = (v − u) / a = ({fmt(v)} − {fmt(u)}) / {fmt(a)} = {q(t, 's')}",
                  f"s = (v² − u²) / (2a) = ({fmt(v)}² − {fmt(u)}²) / (2 × {fmt(a)}) = {q(s, 'm')}"]
        solved = {"time": t, "displacement": s}
    elif known == "uvt":
        v = vel(final_velocity, "final_velocity", "Final velocity v")
        t = to_si(positive(time, field="time", label="Time t"), "time", time_unit, field="time_unit")
        a = (v - u) / t
        s = (u + v) * t / 2
        steps += [f"a = (v − u) / t = ({fmt(v)} − {fmt(u)}) / {fmt(t)} = {q(a, 'm/s²')}",
                  f"s = (u + v)·t / 2 = ({fmt(u)} + {fmt(v)}) × {fmt(t)} / 2 = {q(s, 'm')}"]
        solved = {"acceleration": a, "displacement": s}
    else:
        raise InputValidationError(f"Unknown combination '{known}'. Use uat, uva or uvt.", field="known")

    shown = {
        "final_velocity": ("Final velocity v", "velocity", velocity_unit),
        "time": ("Time t", "time", time_unit),
        "acceleration": ("Acceleration a", "acceleration", acceleration_unit),
        "displacement": ("Displacement s", "length", distance_unit),
    }
    outputs = []
    for key, value in solved.items():
        label, category, unit = shown[key]
        outputs.append(Metric(key=key, label=label, value=rounded(from_si(value, category, unit, field=f"{key}_unit")), unit=unit))
    entered = {
        "initial_velocity": ("Initial velocity u", initial_velocity, velocity_unit),
        "final_velocity": ("Final velocity v", final_velocity, velocity_unit),
        "acceleration": ("Acceleration a", acceleration, acceleration_unit),
        "time": ("Time t", time, time_unit),
    }
    inputs = [Metric(key=k, label=label, value=v_, unit=unit) for k, (label, v_, unit) in entered.items()
              if k in {"uat": ("initial_velocity", "acceleration", "time"), "uva": ("initial_velocity", "final_velocity", "acceleration"),
                       "uvt": ("initial_velocity", "final_velocity", "time")}[known] and v_ is not None]
    summary = "; ".join(f"{m.label} = {q(m.value, m.unit)}" for m in outputs) + "."  # type: ignore[arg-type]
    return eng_result(
        calculator="force_motion", title="Constant-acceleration motion",
        formula="v = u + a·t;  s = u·t + ½·a·t²;  v² = u² + 2·a·s",
        summary=summary, steps=steps, inputs=inputs, outputs=outputs,
        assumptions=ASSUMPTIONS + ["The acceleration is constant throughout the interval."],
        limitations=["Air resistance, friction and other varying forces are not modelled."],
        extra_details={"mode": mode, "known": known},
    )
