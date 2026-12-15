"""ENGINEER unit categories. Conversion machinery: app/services/calculators/units.py.

Every factor is an exact definition or derived exactly from exact definitions:
    inch = 0.0254 m, foot = 0.3048 m, pound = 0.453 592 37 kg, standard gravity g₀ = 9.806 65 m/s²,
    lbf = lb × g₀, kgf = kg × g₀, thermochemical calorie = 4.184 J, IT Btu = 1055.055 852 62 J,
    mechanical horsepower = 550 ft·lbf/s, metric horsepower = 75 kgf·m/s.
"""

import math

from app.services.calculators import units as shared
from app.services.calculators.units import MICRO, Unit, UnitCategory, index_categories

G0 = 9.80665  # standard gravity, m/s² (exact, CGPM 1901)
INCH = 0.0254
FOOT = 0.3048
POUND = 0.45359237
LBF = POUND * G0  # 4.448 221 615 260 5 N
BTU_IT = 1055.05585262
PSI = LBF / INCH**2

CATEGORIES = index_categories(
    UnitCategory("force", "Force", "N", (
        Unit("N", "newton", 1.0), Unit("kN", "kilonewton", 1e3), Unit("MN", "meganewton", 1e6),
        Unit("lbf", "pound-force", LBF), Unit("kgf", "kilogram-force", G0),
    ), allow_negative=True),
    UnitCategory("stress", "Stress / pressure", "Pa", (
        Unit("Pa", "pascal", 1.0), Unit("kPa", "kilopascal", 1e3), Unit("MPa", "megapascal", 1e6),
        Unit("GPa", "gigapascal", 1e9), Unit("N/mm²", "newton per square millimetre", 1e6),
        Unit("bar", "bar", 1e5), Unit("psi", "pound-force per square inch", PSI), Unit("ksi", "kilopound per square inch", PSI * 1e3),
    ), allow_negative=True),
    UnitCategory("energy", "Energy / work", "J", (
        Unit("J", "joule", 1.0), Unit("kJ", "kilojoule", 1e3), Unit("MJ", "megajoule", 1e6),
        Unit("Wh", "watt-hour", 3600.0), Unit("kWh", "kilowatt-hour", 3.6e6), Unit("ft·lbf", "foot-pound-force", FOOT * LBF),
        Unit("cal", "calorie (thermochemical)", 4.184), Unit("kcal", "kilocalorie (thermochemical)", 4184.0),
        Unit("Btu", "British thermal unit (IT)", BTU_IT),
    ), allow_negative=True),
    UnitCategory("power", "Power", "W", (
        Unit("W", "watt", 1.0), Unit("kW", "kilowatt", 1e3), Unit("MW", "megawatt", 1e6),
        Unit("hp", "horsepower (mechanical)", 550 * FOOT * LBF), Unit("PS", "horsepower (metric)", 75 * G0),
        Unit("Btu/h", "Btu (IT) per hour", BTU_IT / 3600),
    ), allow_negative=True),
    UnitCategory("torque", "Torque", "N·m", (
        Unit("N·m", "newton-metre", 1.0), Unit("kN·m", "kilonewton-metre", 1e3), Unit("N·mm", "newton-millimetre", 1e-3),
        Unit("lbf·ft", "pound-force foot", LBF * FOOT), Unit("lbf·in", "pound-force inch", LBF * INCH),
    ), allow_negative=True),
    UnitCategory("length", "Length", "m", (
        Unit("m", "metre", 1.0), Unit("km", "kilometre", 1e3), Unit("cm", "centimetre", 1e-2), Unit("mm", "millimetre", 1e-3),
        Unit(f"{MICRO}m", "micrometre", 1e-6), Unit("in", "inch", INCH), Unit("ft", "foot", FOOT),
        Unit("yd", "yard", 3 * FOOT), Unit("mi", "mile", 5280 * FOOT),
    )),
    UnitCategory("area", "Area", "m²", (
        Unit("m²", "square metre", 1.0), Unit("cm²", "square centimetre", 1e-4), Unit("mm²", "square millimetre", 1e-6),
        Unit("in²", "square inch", INCH**2), Unit("ft²", "square foot", FOOT**2),
    )),
    UnitCategory("volume", "Volume", "m³", (
        Unit("m³", "cubic metre", 1.0), Unit("L", "litre", 1e-3), Unit("cm³", "cubic centimetre", 1e-6),
        Unit("mm³", "cubic millimetre", 1e-9), Unit("in³", "cubic inch", INCH**3), Unit("ft³", "cubic foot", FOOT**3),
    )),
    UnitCategory("mass", "Mass", "kg", (
        Unit("kg", "kilogram", 1.0), Unit("g", "gram", 1e-3), Unit("t", "tonne", 1e3), Unit("lb", "pound", POUND),
    )),
    UnitCategory("time", "Time", "s", (
        Unit("s", "second", 1.0), Unit("ms", "millisecond", 1e-3), Unit("min", "minute", 60.0), Unit("h", "hour", 3600.0),
    )),
    UnitCategory("velocity", "Speed", "m/s", (
        Unit("m/s", "metre per second", 1.0), Unit("km/h", "kilometre per hour", 1 / 3.6),
        Unit("ft/s", "foot per second", FOOT), Unit("mph", "mile per hour", 5280 * FOOT / 3600),
    ), allow_negative=True),
    UnitCategory("acceleration", "Acceleration", "m/s²", (
        Unit("m/s²", "metre per second squared", 1.0), Unit("g₀", "standard gravity", G0), Unit("ft/s²", "foot per second squared", FOOT),
    ), allow_negative=True),
    UnitCategory("angular_velocity", "Angular speed", "rad/s", (
        Unit("rad/s", "radian per second", 1.0), Unit("rpm", "revolution per minute", 2 * math.pi / 60),
        Unit("rev/s", "revolution per second", 2 * math.pi), Unit("°/s", "degree per second", math.pi / 180),
    ), allow_negative=True),
    UnitCategory("density", "Density", "kg/m³", (
        Unit("kg/m³", "kilogram per cubic metre", 1.0), Unit("g/cm³", "gram per cubic centimetre", 1e3),
        Unit("lb/ft³", "pound per cubic foot", POUND / FOOT**3),
    )),
    UnitCategory("temperature", "Temperature", "K", (
        Unit("K", "kelvin", 1.0), Unit("°C", "degree Celsius", 1.0), Unit("°F", "degree Fahrenheit", 5 / 9),
    ), allow_negative=True),
    UnitCategory("temperature_difference", "Temperature difference", "K", (
        Unit("K", "kelvin (difference)", 1.0), Unit("°C", "degree Celsius (difference)", 1.0),
        Unit("°F", "degree Fahrenheit (difference)", 5 / 9),
    ), allow_negative=True),
    UnitCategory("expansion_coefficient", "Thermal expansion coefficient", "1/K", (
        Unit("1/K", "per kelvin", 1.0), Unit("10⁻⁶/K", "per million per kelvin (µm/(m·K))", 1e-6),
        Unit("1/°F", "per degree Fahrenheit", 9 / 5), Unit("10⁻⁶/°F", "per million per degree Fahrenheit", 9e-6 / 5),
    ), allow_negative=True),
)


def get_category(key: str, *, field: str = "category") -> UnitCategory:
    return shared.get_category(CATEGORIES, key, field=field)


def unit_of(category_key: str, symbol: str, *, field: str) -> tuple[UnitCategory, Unit]:
    category = CATEGORIES[category_key]
    return category, shared.get_unit(category, symbol, field=field)


def to_si(value: float, category_key: str, symbol: str, *, field: str) -> float:
    """Convert a value in `symbol` to the category's SI base unit."""
    category, unit = unit_of(category_key, symbol, field=field)
    return shared.to_base(value, category, unit)


def from_si(value: float, category_key: str, symbol: str, *, field: str) -> float:
    category, unit = unit_of(category_key, symbol, field=field)
    return shared.from_base(value, category, unit)


def catalogue() -> dict:
    return shared.catalogue(CATEGORIES)
