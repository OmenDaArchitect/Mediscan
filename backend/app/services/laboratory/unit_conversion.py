"""Unit conversion within one category (mass, volume, amount, length, concentration, pressure, temperature)."""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import fmt, lab_result, number, q, rounded
from app.services.laboratory.units import ABSOLUTE_ZERO_K, from_base, get_category, get_unit, to_base

TEMPERATURE_FORMULAS = "K = °C + 273.15;  K = (°F − 32) × 5/9 + 273.15"


def convert_units(category: str, value: float | None, from_unit: str, to_unit: str) -> ResultEnvelope:
    cat = get_category(category)
    src = get_unit(cat, from_unit, field="from_unit")
    dst = get_unit(cat, to_unit, field="to_unit")
    x = number(value, field="value", label="Value")
    if not cat.allow_negative and x < 0:
        raise InputValidationError(f"A {cat.label.lower()} cannot be negative.", field="value")

    base = to_base(x, cat, src)
    if cat.key == "temperature" and base < ABSOLUTE_ZERO_K - 1e-9:
        raise InputValidationError(f"{q(x, src.symbol)} is below absolute zero (0 K).", field="value")
    result = from_base(base, cat, dst)

    if cat.key == "temperature":
        formula = TEMPERATURE_FORMULAS
        steps = [f"Convert to kelvin: {q(x, src.symbol)} = {q(base, 'K')}", f"Convert to {dst.symbol}: {q(base, 'K')} = {q(result, dst.symbol)}"]
    else:
        formula = f"value[{dst.symbol}] = value[{src.symbol}] × ({src.symbol} → {cat.base}) / ({dst.symbol} → {cat.base})"
        steps = [
            f"1 {src.symbol} = {fmt(src.factor)} {cat.base}; 1 {dst.symbol} = {fmt(dst.factor)} {cat.base}",
            f"{q(x, src.symbol)} × {fmt(src.factor)} = {q(base, cat.base)}",
            f"{q(base, cat.base)} / {fmt(dst.factor)} = {q(result, dst.symbol)}",
        ]

    assumptions = ["Conversion factors are exact SI definitions (e.g. 1 atm = 101 325 Pa, 760 mmHg = 1 atm)."]
    if cat.key == "temperature":
        assumptions = ["Converts temperature values (points on a scale), not temperature differences."]

    return lab_result(
        calculator="unit_conversion", title=f"Unit conversion ({cat.label.lower()})",
        summary=f"{q(x, src.symbol)} = {q(result, dst.symbol)}.",
        formula=formula, steps=steps,
        inputs=[Metric(key="value", label=f"Value ({src.name})", value=x, unit=src.symbol)],
        outputs=[Metric(key="result", label=f"Result ({dst.name})", value=rounded(result), unit=dst.symbol)],
        assumptions=assumptions,
    )
