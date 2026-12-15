"""LAB unit categories. The conversion machinery lives in app/services/calculators/units.py;
this module defines which units the LAB calculators offer and keeps the original LAB function
names (get_category, find_unit, catalogue, ...) working.

Every factor is an exact SI definition, so conversions are as precise as floating point allows.
"""

from app.services.calculators import units as shared
from app.services.calculators.units import (  # noqa: F401  (re-exported for existing imports)
    ABSOLUTE_ZERO_K,
    MICRO,
    Unit,
    UnitCategory,
    from_base,
    get_unit,
    to_base,
)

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


def get_category(key: str, *, field: str = "category") -> UnitCategory:
    return shared.get_category(CATEGORIES, key, field=field)


def find_unit(symbol: str, categories: tuple[str, ...], *, field: str) -> tuple[UnitCategory, Unit]:
    """Find a unit in any of the given LAB categories (e.g. a concentration that may be molar or mass based)."""
    return shared.find_unit(CATEGORIES, symbol, categories, field=field)


def catalogue() -> dict:
    """LAB unit lists for the frontend's drop-downs."""
    return shared.catalogue(CATEGORIES)
