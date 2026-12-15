"""Mechanical work, energy, power and torque.

    Work:              W = F·d·cos θ        (θ = angle between force and displacement, 0–180°)
    Kinetic energy:    KE = ½·m·v²
    Potential energy:  PE = m·g₀·h          (h relative to a chosen reference level; may be negative)
    Power from work:   P = W / t
    Power from force:  P = F·v              (force and velocity in the same direction)
    Torque:            τ = F·r·sin θ        (θ = angle between force and lever arm, 0–180°)
    Rotational power:  P = τ·ω,  ω = 2π·n / 60 for n in rpm
"""

import math
from typing import Literal

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import fmt, number, positive, q, rounded
from app.services.engineering.common import eng_result
from app.services.engineering.units import G0, from_si, to_si

Mode = Literal["work", "kinetic_energy", "potential_energy", "power_from_work", "power_from_force", "torque", "rotational_power"]

IDEAL = "Ideal mechanics: no friction, heat or other losses (efficiency is not modelled)."


def _angle(value: float | None, default: float) -> float:
    theta = default if value is None else number(value, field="angle", label="Angle θ")
    if not 0 <= theta <= 180:
        raise InputValidationError("The angle θ must be between 0° and 180°.", field="angle")
    return theta


def work_power_torque(
    mode: Mode,
    *,
    force: float | None = None, force_unit: str = "N",
    distance: float | None = None, distance_unit: str = "m",
    angle: float | None = None,
    mass: float | None = None, mass_unit: str = "kg",
    velocity: float | None = None, velocity_unit: str = "m/s",
    height: float | None = None,
    work: float | None = None, time: float | None = None, time_unit: str = "s",
    radius: float | None = None,
    torque: float | None = None, torque_unit: str = "N·m",
    angular_velocity: float | None = None, angular_velocity_unit: str = "rpm",
    energy_unit: str = "J", power_unit: str = "W",
) -> ResultEnvelope:
    inputs: list[Metric] = []
    warnings: list[str] = []
    assumptions = [IDEAL]

    def take(value: float | None, key: str, label: str, category: str, unit: str, *, must_be_positive: bool = False) -> float:
        checked = positive(value, field=key, label=label) if must_be_positive else number(value, field=key, label=label)
        inputs.append(Metric(key=key, label=label, value=checked, unit=unit))
        return to_si(checked, category, unit, field=f"{key}_unit")

    if mode == "work":
        f = take(force, "force", "Force F", "force", force_unit)
        d = take(distance, "distance", "Distance d", "length", distance_unit, must_be_positive=True)
        theta = _angle(angle, 0)
        inputs.append(Metric(key="angle", label="Angle θ", value=theta, unit="°"))
        result_si = f * d * math.cos(math.radians(theta))
        if abs(result_si) < 1e-12 * max(abs(f * d), 1):
            result_si = 0.0  # cos 90° is not exactly zero in floating point
        steps = [f"W = F·d·cos θ = {fmt(f)} N × {fmt(d)} m × cos {fmt(theta)}° = {q(result_si, 'J')}"]
        key, label, category, unit, title, formula = "work", "Work W", "energy", energy_unit, "Mechanical work", "W = F · d · cos θ"
        assumptions.append("The force is constant in size and direction over the whole distance.")
        if result_si < 0:
            warnings.append("Negative work: the force acts against the direction of motion (θ > 90°).")

    elif mode == "kinetic_energy":
        m = take(mass, "mass", "Mass m", "mass", mass_unit, must_be_positive=True)
        v = take(velocity, "velocity", "Speed v", "velocity", velocity_unit)
        result_si = 0.5 * m * v**2
        steps = [f"KE = ½·m·v² = 0.5 × {fmt(m)} kg × ({fmt(v)} m/s)² = {q(result_si, 'J')}"]
        key, label, category, unit, title, formula = "kinetic_energy", "Kinetic energy KE", "energy", energy_unit, "Kinetic energy", "KE = ½ · m · v²"
        assumptions.append("Translational kinetic energy of a rigid body (rotation not included).")

    elif mode == "potential_energy":
        m = take(mass, "mass", "Mass m", "mass", mass_unit, must_be_positive=True)
        h = take(height, "height", "Height h", "length", distance_unit)
        result_si = m * G0 * h
        steps = [f"PE = m·g₀·h = {fmt(m)} kg × 9.80665 m/s² × {fmt(h)} m = {q(result_si, 'J')}"]
        key, label, category, unit, title, formula = "potential_energy", "Potential energy PE", "energy", energy_unit, "Gravitational potential energy", "PE = m · g₀ · h"
        assumptions.append("Uniform standard gravity g₀ = 9.806 65 m/s²; h is measured from a chosen reference level.")

    elif mode == "power_from_work":
        w = take(work, "work", "Work W", "energy", energy_unit)
        t = take(time, "time", "Time t", "time", time_unit, must_be_positive=True)
        result_si = w / t
        steps = [f"P = W / t = {fmt(w)} J / {fmt(t)} s = {q(result_si, 'W')}"]
        key, label, category, unit, title, formula = "power", "Average power P", "power", power_unit, "Power from work", "P = W / t"
        assumptions.append("Average power over the time interval.")

    elif mode == "power_from_force":
        f = take(force, "force", "Force F", "force", force_unit)
        v = take(velocity, "velocity", "Speed v", "velocity", velocity_unit)
        result_si = f * v
        steps = [f"P = F·v = {fmt(f)} N × {fmt(v)} m/s = {q(result_si, 'W')}"]
        key, label, category, unit, title, formula = "power", "Power P", "power", power_unit, "Power from force and speed", "P = F · v"
        assumptions.append("Force and velocity act along the same line.")

    elif mode == "torque":
        f = take(force, "force", "Force F", "force", force_unit)
        r = take(radius, "radius", "Lever arm r", "length", distance_unit, must_be_positive=True)
        theta = _angle(angle, 90)
        inputs.append(Metric(key="angle", label="Angle θ", value=theta, unit="°"))
        result_si = f * r * math.sin(math.radians(theta))
        if abs(result_si) < 1e-12 * max(abs(f * r), 1):
            result_si = 0.0  # sin 180° is not exactly zero in floating point
        steps = [f"τ = F·r·sin θ = {fmt(f)} N × {fmt(r)} m × sin {fmt(theta)}° = {q(result_si, 'N·m')}"]
        key, label, category, unit, title, formula = "torque", "Torque τ", "torque", torque_unit, "Torque", "τ = F · r · sin θ"
        assumptions.append("r is the distance from the axis to the point where the force acts; θ is the angle between them.")

    elif mode == "rotational_power":
        tau = take(torque, "torque", "Torque τ", "torque", torque_unit)
        omega = take(angular_velocity, "angular_velocity", "Rotational speed", "angular_velocity", angular_velocity_unit)
        result_si = tau * omega
        omega_step = f"ω = {q(inputs[-1].value, angular_velocity_unit)} = {q(omega, 'rad/s')}"  # type: ignore[arg-type]
        if angular_velocity_unit == "rpm":
            omega_step = f"ω = 2π·n / 60 = 2π × {fmt(inputs[-1].value)} / 60 = {q(omega, 'rad/s')}"  # type: ignore[arg-type]
        steps = [omega_step, f"P = τ·ω = {fmt(tau)} N·m × {fmt(omega)} rad/s = {q(result_si, 'W')}"]
        key, label, category, unit, title, formula = "power", "Power P", "power", power_unit, "Rotational power", "P = τ · ω,  ω = 2π·n / 60"
        assumptions.append("Constant torque and speed (steady state).")

    else:
        raise InputValidationError(f"Unknown mode '{mode}'.", field="mode")

    answer = from_si(result_si, category, unit, field=f"{category}_unit")
    if unit != {"energy": "J", "power": "W", "torque": "N·m"}[category]:
        steps.append(f"Express in {unit}: {q(answer, unit)}")
    return eng_result(
        calculator="work_power_torque", title=title, formula=formula,
        summary=f"{label} = {q(answer, unit)}.", steps=steps, inputs=inputs,
        outputs=[Metric(key=key, label=label, value=rounded(answer), unit=unit)],
        warnings=warnings, assumptions=assumptions, extra_details={"mode": mode},
    )
