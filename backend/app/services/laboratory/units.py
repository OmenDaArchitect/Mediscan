"""Laboratory units and conversions.

Every unit is stored as a factor to one base unit per category (for example, mass in grams).
Factors are exact SI definitions, so conversions are as precise as floating point allows.
Temperature is the exception: its scales have different zero points, so it uses formulas.
"""

from dataclasses import dataclass

from app.domain.exceptions import InputValidationError

MICRO = "µ"  # U+00B5 micro sign, used in unit symbols such as µL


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


_ATM_PA = 101_325.0  # standard atmosphere, exact by definition
_PSI_PA = 0.45359237 * 9.80665 / 0.0254**2  # lbf/in², exact from the pound and inch definitions

CATEGORIES: dict[str, UnitCategory] = {
    c.key: c
    for c in [
        UnitCategory("mass", "Mass", "g", (
            Unit("kg", "kilogram", 1e3), Unit("g", "gram", 1.0), Unit("mg", "milligram", 1e-3),
            Unit(f"{MICRO}g", "microgram", 1e-6), Unit("ng", "nanogram", 1e-9),
        )),
        UnitCategory("volume", "Volume", "L", (
            Unit("L", "litre", 1.0), Unit("dL", "decilitre", 1e-1), Unit("mL", "millilitre", 1e-3),
            Unit(f"{MICRO}L", "microlitre", 1e-6), Unit("m³", "cubic metre", 1e3), Unit("cm³", "cubic centimetre", 1e-3),
        )),
        UnitCategory("amount", "Amount of substance", "mol", (
            Unit("mol", "mole", 1.0), Unit("mmol", "millimole", 1e-3),
            Unit(f"{MICRO}mol", "micromole", 1e-6), Unit("nmol", "nanomole", 1e-9),
        )),
        UnitCategory("length", "Length", "m", (
            Unit("m", "metre", 1.0), Unit("cm", "centimetre", 1e-2), Unit("mm", "millimetre", 1e-3),
            Unit(f"{MICRO}m", "micrometre", 1e-6), Unit("nm", "nanometre", 1e-9),
        )),
        UnitCategory("molar_concentration", "Molar concentration", "mol/L", (
            Unit("mol/L", "mole per litre (M)", 1.0), Unit("mmol/L", "millimole per litre (mM)", 1e-3),
            Unit(f"{MICRO}mol/L", "micromole per litre (µM)", 1e-6), Unit("nmol/L", "nanomole per litre (nM)", 1e-9),
        )),
        UnitCategory("mass_concentration", "Mass concentration", "g/L", (
            Unit("g/L", "gram per litre", 1.0), Unit("mg/mL", "milligram per millilitre", 1.0),
            Unit("mg/L", "milligram per litre", 1e-3), Unit(f"{MICRO}g/mL", "microgram per millilitre", 1e-3),
            Unit(f"{MICRO}g/L", "microgram per litre", 1e-6),
        )),
        UnitCategory("pressure", "Pressure", "Pa", (
            Unit("Pa", "pascal", 1.0), Unit("kPa", "kilopascal", 1e3), Unit("bar", "bar", 1e5),
            Unit("atm", "standard atmosphere", _ATM_PA), Unit("mmHg", "millimetre of mercury", _ATM_PA / 760),
            Unit("psi", "pound-force per square inch", _PSI_PA),
        )),
        UnitCategory("temperature", "Temperature", "K", (
            Unit("K", "kelvin", 1.0), Unit("°C", "degree Celsius", 1.0), Unit("°F", "degree Fahrenheit", 5 / 9),
        ), allow_negative=True),
    ]
}

CONCENTRATION_CATEGORIES = ("molar_concentration", "mass_concentration")
ABSOLUTE_ZERO_K = 0.0


def get_category(key: str, *, field: str = "category") -> UnitCategory:
    if key not in CATEGORIES:
        raise InputValidationError(f"Unknown unit category '{key}'.", field=field)
    return CATEGORIES[key]


def get_unit(category: UnitCategory, symbol: str, *, field: str) -> Unit:
    for unit in category.units:
        if unit.symbol == symbol:
            return unit
    allowed = ", ".join(u.symbol for u in category.units)
    raise InputValidationError(f"'{symbol}' is not a {category.label.lower()} unit. Use one of: {allowed}.", field=field)


def find_unit(symbol: str, categories: tuple[str, ...], *, field: str) -> tuple[UnitCategory, Unit]:
    """Find a unit in any of the given categories (e.g. a concentration that may be molar or mass based)."""
    for key in categories:
        for unit in CATEGORIES[key].units:
            if unit.symbol == symbol:
                return CATEGORIES[key], unit
    allowed = ", ".join(u.symbol for key in categories for u in CATEGORIES[key].units)
    raise InputValidationError(f"'{symbol}' is not a supported unit here. Use one of: {allowed}.", field=field)


def to_base(value: float, category: UnitCategory, unit: Unit) -> float:
    if category.key == "temperature":
        return _temperature_to_kelvin(value, unit.symbol)
    return value * unit.factor


def from_base(value: float, category: UnitCategory, unit: Unit) -> float:
    if category.key == "temperature":
        return _kelvin_to_temperature(value, unit.symbol)
    return value / unit.factor


def _temperature_to_kelvin(value: float, symbol: str) -> float:
    if symbol == "K":
        return value
    if symbol == "°C":
        return value + 273.15
    return (value - 32) * 5 / 9 + 273.15  # °F


def _kelvin_to_temperature(kelvin: float, symbol: str) -> float:
    if symbol == "K":
        return kelvin
    if symbol == "°C":
        return kelvin - 273.15
    return (kelvin - 273.15) * 9 / 5 + 32  # °F


def catalogue() -> dict:
    """Unit lists for the frontend's drop-downs (single source of truth)."""
    return {
        key: {"label": c.label, "base": c.base, "units": [{"symbol": u.symbol, "name": u.name} for u in c.units]}
        for key, c in CATEGORIES.items()
    }
