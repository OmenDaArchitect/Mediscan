"""Engineering unit conversion within one category."""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import fmt, number, q, rounded
from app.services.calculators.units import ABSOLUTE_ZERO_K, TEMPERATURE, from_base, get_unit, to_base
from app.services.engineering.common import eng_result
from app.services.engineering.units import get_category

TEMPERATURE_FORMULAS = "K = °C + 273.15;  K = (°F − 32) × 5/9 + 273.15"


def convert_engineering_units(category: str, value: float | None, from_unit: str, to_unit: str) -> ResultEnvelope:
    cat = get_category(category)
    src = get_unit(cat, from_unit, field="from_unit")
    dst = get_unit(cat, to_unit, field="to_unit")
    x = number(value, field="value", label="Value")
    if not cat.allow_negative and x < 0:
        raise InputValidationError(f"A {cat.label.lower()} cannot be negative.", field="value")

    base = to_base(x, cat, src)
    if cat.key == TEMPERATURE and base < ABSOLUTE_ZERO_K - 1e-9:
        raise InputValidationError(f"{q(x, src.symbol)} is below absolute zero (0 K).", field="value")
    result = from_base(base, cat, dst)

    if cat.key == TEMPERATURE:
        formula = TEMPERATURE_FORMULAS
        steps = [f"Convert to kelvin: {q(x, src.symbol)} = {q(base, 'K')}", f"Convert to {dst.symbol}: {q(base, 'K')} = {q(result, dst.symbol)}"]
        assumptions = ["Converts temperature values (points on a scale). For a change in temperature use “Temperature difference”."]
    else:
        formula = f"value[{dst.symbol}] = value[{src.symbol}] × ({src.symbol} → {cat.base}) / ({dst.symbol} → {cat.base})"
        steps = [
            f"1 {src.symbol} = {fmt(src.factor)} {cat.base}; 1 {dst.symbol} = {fmt(dst.factor)} {cat.base}",
            f"{q(x, src.symbol)} × {fmt(src.factor)} = {q(base, cat.base)}",
            f"{q(base, cat.base)} / {fmt(dst.factor)} = {q(result, dst.symbol)}",
        ]
        assumptions = ["Conversion factors are exact definitions (e.g. 1 in = 25.4 mm, 1 lb = 0.453 592 37 kg, g₀ = 9.806 65 m/s²)."]
        if cat.key == "temperature_difference":
            assumptions.append("A temperature difference has no offset: a change of 1 °C equals a change of 1 K, and 1 °F equals 5/9 K.")

    return eng_result(
        calculator="unit_conversion", title=f"Unit conversion ({cat.label.lower()})",
        summary=f"{q(x, src.symbol)} = {q(result, dst.symbol)}.",
        formula=formula, steps=steps,
        inputs=[Metric(key="value", label=f"Value ({src.name})", value=x, unit=src.symbol)],
        outputs=[Metric(key="result", label=f"Result ({dst.name})", value=rounded(result), unit=dst.symbol)],
        assumptions=assumptions,
    )
