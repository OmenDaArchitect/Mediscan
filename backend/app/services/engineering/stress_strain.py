"""Stress and strain for a uniaxially loaded member (linear-elastic, engineering stress/strain).

    Cross-section:  A given directly, circle A = πd²/4, rectangle A = b·h, tube A = π(D² − d²)/4
    Stress:         σ = F / A                (tension positive, compression negative)
    Strain:         ε = ΔL / L₀
    Hooke's law:    E = σ / ε                (enter two of σ, ε, E)
    Elongation:     ΔL = F·L₀ / (A·E)
"""

import math
from typing import Literal

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import exactly_one_unknown, fmt, number, positive, q, rounded
from app.services.engineering.common import eng_result
from app.services.engineering.units import from_si, to_si

Mode = Literal["stress", "strain", "hooke", "elongation"]
Section = Literal["area", "circle", "rectangle", "tube"]
LINEAR_STRAIN_WARNING = 0.005  # 0.5 %: beyond this the linear-elastic assumption often fails

ASSUMPTIONS = [
    "Uniform, straight member loaded along its axis; stress is evenly distributed over the cross-section.",
    "Linear-elastic, isotropic material (Hooke's law), small deformations.",
    "Engineering stress and strain (based on the original cross-section and length).",
    "Sign convention: tension and elongation positive, compression and shortening negative.",
]
LIMITATIONS = [
    "Ignores stress concentrations (holes, notches, fillets), buckling, bending, fatigue, plasticity and creep.",
]


def _section_area(section: Section, dims: dict[str, float | None], unit: str, area_unit: str) -> tuple[float, str]:
    """Return the cross-sectional area in m² and a step describing it."""
    if section == "area":
        a = positive(dims.get("area"), field="area", label="Cross-sectional area")
        a_m2 = to_si(a, "area", area_unit, field="area_unit")
        return a_m2, f"A = {q(a, area_unit)} = {q(a_m2 * 1e6, 'mm²')}"
    to_m = lambda key, label: to_si(positive(dims.get(key), field=key, label=label), "length", unit, field="dimension_unit")  # noqa: E731
    if section == "circle":
        d = to_m("diameter", "Diameter")
        a_m2 = math.pi * d**2 / 4
        return a_m2, f"A = π·d²/4 = π × ({fmt(d * 1e3)} mm)² / 4 = {q(a_m2 * 1e6, 'mm²')}"
    if section == "rectangle":
        b, h = to_m("width", "Width"), to_m("height", "Height")
        a_m2 = b * h
        return a_m2, f"A = b·h = {fmt(b * 1e3)} mm × {fmt(h * 1e3)} mm = {q(a_m2 * 1e6, 'mm²')}"
    if section == "tube":
        outer, inner = to_m("outer_diameter", "Outer diameter"), to_m("inner_diameter", "Inner diameter")
        if inner >= outer:
            raise InputValidationError("The inner diameter must be smaller than the outer diameter.", field="inner_diameter")
        a_m2 = math.pi * (outer**2 - inner**2) / 4
        return a_m2, f"A = π(D² − d²)/4 = π × (({fmt(outer * 1e3)} mm)² − ({fmt(inner * 1e3)} mm)²) / 4 = {q(a_m2 * 1e6, 'mm²')}"
    raise InputValidationError(f"Unknown cross-section '{section}'.", field="section")


def _strain_warning(strain: float) -> list[str]:
    if abs(strain) > LINEAR_STRAIN_WARNING:
        return [f"Strain of {fmt(strain * 100)} % exceeds 0.5 %; the linear-elastic assumption may not hold for many materials."]
    return []


def stress_strain(
    mode: Mode,
    *,
    force: float | None = None, force_unit: str = "kN",
    section: Section = "circle", area: float | None = None, area_unit: str = "mm²",
    diameter: float | None = None, width: float | None = None, height: float | None = None,
    outer_diameter: float | None = None, inner_diameter: float | None = None, dimension_unit: str = "mm",
    original_length: float | None = None, delta_length: float | None = None, length_unit: str = "mm",
    stress: float | None = None, strain: float | None = None, modulus: float | None = None,
    stress_unit: str = "MPa", modulus_unit: str = "GPa",
) -> ResultEnvelope:
    dims = {"area": area, "diameter": diameter, "width": width, "height": height,
            "outer_diameter": outer_diameter, "inner_diameter": inner_diameter}
    steps: list[str] = []
    inputs: list[Metric] = []
    outputs: list[Metric] = []
    warnings: list[str] = []

    if mode in ("stress", "elongation"):
        f = number(force, field="force", label="Force")
        if f == 0:
            raise InputValidationError("Force must not be zero.", field="force")
        f_n = to_si(f, "force", force_unit, field="force_unit")
        a_m2, area_step = _section_area(section, dims, dimension_unit, area_unit)
        sigma = f_n / a_m2
        steps += [f"F = {q(f, force_unit)} = {q(f_n, 'N')}", area_step,
                  f"σ = F / A = {fmt(f_n)} N / {fmt(a_m2 * 1e6)} mm² = {q(sigma / 1e6, 'MPa')}"]
        inputs.append(Metric(key="force", label="Force F", value=f, unit=force_unit))
        inputs += [Metric(key=k, label=k.replace("_", " ").capitalize(), value=v, unit=area_unit if k == "area" else dimension_unit)
                   for k, v in dims.items() if v is not None]
        outputs += [
            Metric(key="area", label="Cross-sectional area A", value=rounded(a_m2 * 1e6), unit="mm²"),
            Metric(key="stress", label="Normal stress σ", value=rounded(from_si(sigma, "stress", stress_unit, field="stress_unit")), unit=stress_unit),
        ]

    if mode == "stress":
        state = "tensile" if sigma > 0 else "compressive"
        summary = f"Normal stress σ = {q(from_si(sigma, 'stress', stress_unit, field='stress_unit'), stress_unit)} ({state})."
        formula = "σ = F / A"

    elif mode == "elongation":
        l0_value = positive(original_length, field="original_length", label="Original length")
        e_value = positive(modulus, field="modulus", label="Young's modulus")
        l0 = to_si(l0_value, "length", length_unit, field="length_unit")
        e_pa = to_si(e_value, "stress", modulus_unit, field="modulus_unit")
        eps = sigma / e_pa
        dl = f_n * l0 / (a_m2 * e_pa)
        steps += [f"L₀ = {q(l0_value, length_unit)} = {q(l0, 'm')}; E = {q(e_value, modulus_unit)} = {q(e_pa, 'Pa')}",
                  f"ε = σ / E = {fmt(sigma)} Pa / {fmt(e_pa)} Pa = {fmt(eps)}",
                  f"ΔL = F·L₀ / (A·E) = {fmt(f_n)} × {fmt(l0)} / ({fmt(a_m2)} × {fmt(e_pa)}) = {q(dl * 1e3, 'mm')}"]
        inputs += [Metric(key="original_length", label="Original length L₀", value=l0_value, unit=length_unit),
                   Metric(key="modulus", label="Young's modulus E", value=e_value, unit=modulus_unit)]
        outputs += [Metric(key="strain", label="Strain ε", value=rounded(eps)),
                    Metric(key="delta_length", label="Change in length ΔL", value=rounded(from_si(dl, "length", length_unit, field="length_unit")), unit=length_unit)]
        warnings += _strain_warning(eps)
        summary = f"The member {'lengthens' if dl > 0 else 'shortens'} by {q(abs(from_si(dl, 'length', length_unit, field='length_unit')), length_unit)} (ε = {fmt(eps)})."
        formula = "σ = F / A;  ε = σ / E;  ΔL = F·L₀ / (A·E)"

    elif mode == "strain":
        l0_value = positive(original_length, field="original_length", label="Original length")
        dl_value = number(delta_length, field="delta_length", label="Change in length")
        if dl_value == 0:
            raise InputValidationError("Change in length must not be zero.", field="delta_length")
        l0 = to_si(l0_value, "length", length_unit, field="length_unit")
        dl = to_si(dl_value, "length", length_unit, field="length_unit")
        if dl <= -l0:
            raise InputValidationError("A member cannot shorten by its whole length or more.", field="delta_length")
        eps = dl / l0
        steps = [f"ε = ΔL / L₀ = {q(dl_value, length_unit)} / {q(l0_value, length_unit)} = {fmt(eps)} = {fmt(eps * 100)} %"]
        inputs = [Metric(key="original_length", label="Original length L₀", value=l0_value, unit=length_unit),
                  Metric(key="delta_length", label="Change in length ΔL", value=dl_value, unit=length_unit)]
        outputs = [Metric(key="strain", label="Strain ε", value=rounded(eps)),
                   Metric(key="strain_percent", label="Strain", value=rounded(eps * 100), unit="%")]
        warnings = _strain_warning(eps)
        summary = f"Engineering strain ε = {fmt(eps)} ({fmt(eps * 100)} %)."
        formula = "ε = ΔL / L₀"

    elif mode == "hooke":
        labels = {"stress": "Stress σ", "strain": "Strain ε", "modulus": "Young's modulus E"}
        unknown = exactly_one_unknown({"stress": stress, "strain": strain, "modulus": modulus}, labels)
        if unknown == "modulus":
            s_pa = to_si(number(stress, field="stress", label="Stress"), "stress", stress_unit, field="stress_unit")
            eps = number(strain, field="strain", label="Strain")
            if s_pa == 0 or eps == 0 or (s_pa > 0) != (eps > 0):
                raise InputValidationError("Stress and strain must both be non-zero and have the same sign to give a positive modulus.", field="strain")
            e_pa = s_pa / eps
            steps = [f"E = σ / ε = {fmt(s_pa)} Pa / {fmt(eps)} = {q(e_pa, 'Pa')} = {q(e_pa / 1e9, 'GPa')}"]
            answer, unit = from_si(e_pa, "stress", modulus_unit, field="modulus_unit"), modulus_unit
        elif unknown == "stress":
            eps = number(strain, field="strain", label="Strain")
            e_pa = to_si(positive(modulus, field="modulus", label="Young's modulus"), "stress", modulus_unit, field="modulus_unit")
            s_pa = e_pa * eps
            steps = [f"σ = E·ε = {fmt(e_pa)} Pa × {fmt(eps)} = {q(s_pa / 1e6, 'MPa')}"]
            answer, unit = from_si(s_pa, "stress", stress_unit, field="stress_unit"), stress_unit
        else:
            s_pa = to_si(number(stress, field="stress", label="Stress"), "stress", stress_unit, field="stress_unit")
            e_pa = to_si(positive(modulus, field="modulus", label="Young's modulus"), "stress", modulus_unit, field="modulus_unit")
            eps = s_pa / e_pa
            steps = [f"ε = σ / E = {fmt(s_pa)} Pa / {fmt(e_pa)} Pa = {fmt(eps)} = {fmt(eps * 100)} %"]
            answer, unit = eps, None
        warnings = _strain_warning(eps)
        entered = {"stress": (stress, stress_unit), "strain": (strain, None), "modulus": (modulus, modulus_unit)}
        inputs = [Metric(key=k, label=labels[k], value=v, unit=u) for k, (v, u) in entered.items() if k != unknown and v is not None]
        outputs = [Metric(key=unknown, label=labels[unknown], value=rounded(answer), unit=unit)]
        summary = f"{labels[unknown]} = {q(answer, unit)}."
        formula = "E = σ / ε"

    else:
        raise InputValidationError(f"Unknown mode '{mode}'.", field="mode")

    return eng_result(
        calculator="stress_strain", title={"stress": "Normal stress", "strain": "Strain", "hooke": "Hooke's law",
                                          "elongation": "Axial elongation"}[mode],
        summary=summary, formula=formula, steps=steps, inputs=inputs, outputs=outputs,
        warnings=warnings, assumptions=ASSUMPTIONS, limitations=LIMITATIONS, extra_details={"mode": mode},
    )
