"""Shared unit machinery used by the calculator modules (LAB, ENGINEER).

Each module defines its own unit *categories* (which units exist); this file provides the
building blocks and the conversion logic. Every unit stores a factor to one base unit per
category, e.g. mass in grams. Temperature is the exception: its scales have different zero
points, so a category with key "temperature" is converted with formulas instead of factors.
(A temperature *difference* has no offset, so it is an ordinary factor category.)
"""

from collections.abc import Mapping
from dataclasses import dataclass

from app.domain.exceptions import InputValidationError

MICRO = "µ"  # U+00B5 micro sign, used in unit symbols such as µL
ABSOLUTE_ZERO_K = 0.0
TEMPERATURE = "temperature"


@dataclass(frozen=True)
class Unit:
    symbol: str
    name: str
    factor: float  # value in this unit × factor = value in the category's base unit


@dataclass(frozen=True)
class UnitCategory:
    key: str
    label: str
    base: str  # symbol of the base unit
    units: tuple[Unit, ...]
    allow_negative: bool = False


def index_categories(*categories: UnitCategory) -> dict[str, UnitCategory]:
    return {category.key: category for category in categories}


def get_category(categories: Mapping[str, UnitCategory], key: str, *, field: str = "category") -> UnitCategory:
    if key not in categories:
        raise InputValidationError(f"Unknown unit category '{key}'.", field=field)
    return categories[key]


def get_unit(category: UnitCategory, symbol: str, *, field: str) -> Unit:
    for unit in category.units:
        if unit.symbol == symbol:
            return unit
    allowed = ", ".join(u.symbol for u in category.units)
    raise InputValidationError(f"'{symbol}' is not a {category.label.lower()} unit. Use one of: {allowed}.", field=field)


def find_unit(
    categories: Mapping[str, UnitCategory], symbol: str, keys: tuple[str, ...], *, field: str
) -> tuple[UnitCategory, Unit]:
    """Find a unit in any of the given categories (e.g. a concentration that may be molar or mass based)."""
    for key in keys:
        for unit in categories[key].units:
            if unit.symbol == symbol:
                return categories[key], unit
    allowed = ", ".join(u.symbol for key in keys for u in categories[key].units)
    raise InputValidationError(f"'{symbol}' is not a supported unit here. Use one of: {allowed}.", field=field)


def to_base(value: float, category: UnitCategory, unit: Unit) -> float:
    if category.key == TEMPERATURE:
        return temperature_to_kelvin(value, unit.symbol)
    return value * unit.factor


def from_base(value: float, category: UnitCategory, unit: Unit) -> float:
    if category.key == TEMPERATURE:
        return kelvin_to_temperature(value, unit.symbol)
    return value / unit.factor


def temperature_to_kelvin(value: float, symbol: str) -> float:
    if symbol == "K":
        return value
    if symbol == "°C":
        return value + 273.15
    if symbol == "°F":
        return (value - 32) * 5 / 9 + 273.15
    raise ValueError(f"Unknown temperature unit {symbol!r}")


def kelvin_to_temperature(kelvin: float, symbol: str) -> float:
    if symbol == "K":
        return kelvin
    if symbol == "°C":
        return kelvin - 273.15
    if symbol == "°F":
        return (kelvin - 273.15) * 9 / 5 + 32
    raise ValueError(f"Unknown temperature unit {symbol!r}")


def catalogue(categories: Mapping[str, UnitCategory]) -> dict:
    """Unit lists for the frontend's drop-downs (single source of truth)."""
    return {
        key: {"label": c.label, "base": c.base, "units": [{"symbol": u.symbol, "name": u.name} for u in c.units]}
        for key, c in categories.items()
    }
