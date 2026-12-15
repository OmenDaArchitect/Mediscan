"""Thermal expansion of a solid that is free to expand.

    Linear:       ΔL = α·L₀·ΔT,   L = L₀ + ΔL
    Volume:       ΔV ≈ 3α·V₀·ΔT   (isotropic solid, small strain: β ≈ 3α)
    Coefficient:  α = ΔL / (L₀·ΔT)
    ΔT = T₂ − T₁ (entered directly as a temperature difference, or as two temperatures)
"""

from typing import Literal

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import fmt, number, positive, q, rounded
from app.services.calculators.units import ABSOLUTE_ZERO_K
from app.services.engineering.common import eng_result
from app.services.engineering.units import from_si, to_si

Mode = Literal["linear", "volume", "coefficient"]
MAX_ABS_ALPHA = 1e-3  # 1/K; larger values are typing errors (most solids are about 1e-7 to 3e-4 1/K)

ASSUMPTIONS = [
    "α is constant over the temperature range (it varies with temperature in reality).",
    "The material is isotropic, uniformly heated and free to expand (not restrained).",
]
LIMITATIONS = [
    "Only valid near the temperature range for which α was measured.",
    "Thermal stresses in restrained parts, phase changes and anisotropic materials are not modelled.",
]


def _temperature_change(
    delta_t: float | None, delta_t_unit: str, t1: float | None, t2: float | None, temperature_unit: str,
    inputs: list[Metric], steps: list[str],
) -> float:
    """ΔT in kelvin from either a difference or two temperatures."""
    has_pair = t1 is not None or t2 is not None
    if delta_t is not None and has_pair:
        raise InputValidationError("Give either the temperature change ΔT or the two temperatures T₁ and T₂, not both.", field="delta_t")
    if has_pair:
        t1_k = to_si(number(t1, field="t1", label="Initial temperature T₁"), "temperature", temperature_unit, field="temperature_unit")
        t2_k = to_si(number(t2, field="t2", label="Final temperature T₂"), "temperature", temperature_unit, field="temperature_unit")
        for key, kelvin in (("t1", t1_k), ("t2", t2_k)):
            if kelvin < ABSOLUTE_ZERO_K - 1e-9:
                raise InputValidationError("Temperatures cannot be below absolute zero (0 K).", field=key)
        d = t2_k - t1_k
        inputs += [Metric(key="t1", label="Initial temperature T₁", value=t1, unit=temperature_unit),
                   Metric(key="t2", label="Final temperature T₂", value=t2, unit=temperature_unit)]
        steps.append(f"ΔT = T₂ − T₁ = {q(t2, temperature_unit)} − {q(t1, temperature_unit)} = {q(d, 'K')}")  # type: ignore[arg-type]
    else:
        value = number(delta_t, field="delta_t", label="Temperature change ΔT")
        d = to_si(value, "temperature_difference", delta_t_unit, field="delta_t_unit")
        inputs.append(Metric(key="delta_t", label="Temperature change ΔT", value=value, unit=delta_t_unit))
        steps.append(f"ΔT = {q(value, delta_t_unit)}" + ("" if delta_t_unit == "K" else f" = {q(d, 'K')}"))
    if d == 0:
        raise InputValidationError("The temperature change must not be zero.", field="delta_t" if not has_pair else "t2")
    return d


def thermal_expansion(
    mode: Mode,
    *,
    alpha: float | None = None, alpha_unit: str = "10⁻⁶/K",
    original_length: float | None = None, length_unit: str = "mm",
    delta_length: float | None = None, result_length_unit: str = "mm",
    original_volume: float | None = None, volume_unit: str = "cm³",
    delta_t: float | None = None, delta_t_unit: str = "K",
    t1: float | None = None, t2: float | None = None, temperature_unit: str = "°C",
) -> ResultEnvelope:
    inputs: list[Metric] = []
    steps: list[str] = []
    warnings: list[str] = []
    dt = _temperature_change(delta_t, delta_t_unit, t1, t2, temperature_unit, inputs, steps)

    if mode in ("linear", "volume"):
        a_value = number(alpha, field="alpha", label="Expansion coefficient α")
        a = to_si(a_value, "expansion_coefficient", alpha_unit, field="alpha_unit")
        if a == 0 or abs(a) > MAX_ABS_ALPHA:
            raise InputValidationError(
                f"α = {q(a, '1/K')} is not plausible for a solid; check the value and unit (e.g. 23 × 10⁻⁶/K for some aluminium alloys).",
                field="alpha",
            )
        if a < 0:
            warnings.append("Negative α: the material contracts when heated (true only for a few special materials).")
        inputs.insert(0, Metric(key="alpha", label="Expansion coefficient α", value=a_value, unit=alpha_unit))
        steps.insert(0, f"α = {q(a_value, alpha_unit)} = {q(a, '1/K')}")

    if mode == "linear":
        l0_value = positive(original_length, field="original_length", label="Original length L₀")
        l0 = to_si(l0_value, "length", length_unit, field="length_unit")
        dl = a * l0 * dt
        final = l0 + dl
        steps += [f"ΔL = α·L₀·ΔT = {fmt(a)} 1/K × {fmt(l0)} m × {fmt(dt)} K = {q(dl * 1e3, 'mm')}",
                  f"L = L₀ + ΔL = {q(l0 * 1e3, 'mm')} + {q(dl * 1e3, 'mm')} = {q(final * 1e3, 'mm')}"]
        inputs.append(Metric(key="original_length", label="Original length L₀", value=l0_value, unit=length_unit))
        dl_out = from_si(dl, "length", result_length_unit, field="result_length_unit")
        outputs = [
            Metric(key="delta_length", label="Change in length ΔL", value=rounded(dl_out), unit=result_length_unit),
            Metric(key="final_length", label="Final length L", value=rounded(from_si(final, "length", length_unit, field="length_unit")), unit=length_unit),
            Metric(key="thermal_strain", label="Thermal strain α·ΔT", value=rounded(a * dt)),
        ]
        summary = f"The length {'increases' if dl > 0 else 'decreases'} by {q(abs(dl_out), result_length_unit)} (ΔT = {q(dt, 'K')})."
        title, formula = "Linear thermal expansion", "ΔL = α · L₀ · ΔT"
        assumptions = ASSUMPTIONS

    elif mode == "volume":
        v0_value = positive(original_volume, field="original_volume", label="Original volume V₀")
        v0 = to_si(v0_value, "volume", volume_unit, field="volume_unit")
        dv = 3 * a * v0 * dt
        steps += [f"β ≈ 3α = {q(3 * a, '1/K')}",
                  f"ΔV ≈ 3α·V₀·ΔT = {fmt(3 * a)} × {fmt(v0)} m³ × {fmt(dt)} K = {q(dv, 'm³')}"]
        inputs.append(Metric(key="original_volume", label="Original volume V₀", value=v0_value, unit=volume_unit))
        dv_out = from_si(dv, "volume", volume_unit, field="volume_unit")
        outputs = [Metric(key="delta_volume", label="Change in volume ΔV", value=rounded(dv_out), unit=volume_unit),
                   Metric(key="final_volume", label="Final volume V", value=rounded(v0_value + dv_out), unit=volume_unit)]
        summary = f"The volume {'increases' if dv > 0 else 'decreases'} by about {q(abs(dv_out), volume_unit)}."
        title, formula = "Volumetric thermal expansion", "ΔV ≈ 3α · V₀ · ΔT"
        assumptions = ASSUMPTIONS + ["Volumetric coefficient β ≈ 3α, valid for isotropic solids and small strains."]

    elif mode == "coefficient":
        l0_value = positive(original_length, field="original_length", label="Original length L₀")
        dl_value = number(delta_length, field="delta_length", label="Measured change in length ΔL")
        if dl_value == 0:
            raise InputValidationError("The measured change in length must not be zero.", field="delta_length")
        l0 = to_si(l0_value, "length", length_unit, field="length_unit")
        dl = to_si(dl_value, "length", result_length_unit, field="result_length_unit")
        a = dl / (l0 * dt)
        a_out = from_si(a, "expansion_coefficient", alpha_unit, field="alpha_unit")
        steps += [f"α = ΔL / (L₀·ΔT) = {fmt(dl)} m / ({fmt(l0)} m × {fmt(dt)} K) = {q(a, '1/K')} = {q(a_out, alpha_unit)}"]
        inputs += [Metric(key="original_length", label="Original length L₀", value=l0_value, unit=length_unit),
                   Metric(key="delta_length", label="Measured change in length ΔL", value=dl_value, unit=result_length_unit)]
        if abs(a) > MAX_ABS_ALPHA:
            warnings.append(f"α = {q(a, '1/K')} is far above typical solids; check the measurements and units.")
        outputs = [Metric(key="alpha", label="Expansion coefficient α", value=rounded(a_out), unit=alpha_unit)]
        summary = f"Mean linear expansion coefficient α = {q(a_out, alpha_unit)} over ΔT = {q(dt, 'K')}."
        title, formula = "Expansion coefficient from measurement", "α = ΔL / (L₀ · ΔT)"
        assumptions = ASSUMPTIONS[1:] + ["The result is the mean α over the measured temperature range."]

    else:
        raise InputValidationError(f"Unknown mode '{mode}'.", field="mode")

    return eng_result(
        calculator="thermal_expansion", title=title, formula=formula, summary=summary, steps=steps,
        inputs=inputs, outputs=outputs, warnings=warnings, assumptions=assumptions, limitations=LIMITATIONS,
        extra_details={"mode": mode},
    )
