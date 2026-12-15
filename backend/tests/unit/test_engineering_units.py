"""ENGINEER unit converter. Expected values are exact definitions or follow directly from them."""

import pytest

from app.domain.exceptions import InputValidationError
from app.services.calculators.units import from_base, to_base
from app.services.engineering.unit_conversion import convert_engineering_units
from app.services.engineering.units import CATEGORIES, catalogue


def result(category, x, src, dst):
    r = convert_engineering_units(category, x, src, dst)
    assert r.module == "engineering"
    return next(m.value for m in r.metrics if m.key == "result")


# Displayed results keep 6 significant figures, hence rel=1e-5.
@pytest.mark.parametrize("category, x, src, dst, expected", [
    ("force", 1, "lbf", "N", 4.4482216152605),          # lb × g₀
    ("force", 1, "kgf", "N", 9.80665),
    ("force", 2.5, "kN", "N", 2500),
    ("stress", 1, "ksi", "MPa", 6.894757293168),
    ("stress", 1, "N/mm²", "MPa", 1),
    ("stress", 200, "GPa", "MPa", 200000),
    ("stress", 1, "bar", "psi", 14.503773773),
    ("energy", 1, "kWh", "MJ", 3.6),
    ("energy", 1, "Btu", "J", 1055.05585262),
    ("energy", 1, "kcal", "kJ", 4.184),
    ("energy", 100, "ft·lbf", "J", 135.58179483314),
    ("power", 1, "hp", "W", 745.69987158227),           # 550 ft·lbf/s
    ("power", 1, "PS", "W", 735.49875),                 # 75 kgf·m/s
    ("power", 3412.14163, "Btu/h", "kW", 1.0),
    ("torque", 1, "lbf·ft", "N·m", 1.3558179483314),
    ("torque", 1000, "N·mm", "N·m", 1),
    ("length", 1, "mi", "m", 1609.344),
    ("length", 12, "in", "ft", 1),
    ("area", 1, "in²", "mm²", 645.16),
    ("volume", 1, "ft³", "L", 28.316846592),
    ("mass", 1, "lb", "kg", 0.45359237),
    ("time", 1.5, "h", "min", 90),
    ("velocity", 60, "mph", "km/h", 96.56064),
    ("acceleration", 1, "g₀", "ft/s²", 32.17404856),
    ("angular_velocity", 1000, "rpm", "rad/s", 104.71975512),
    ("density", 1, "g/cm³", "lb/ft³", 62.427960576),
    ("temperature", 100, "°C", "°F", 212),
    ("temperature", -40, "°F", "°C", -40),
    ("temperature_difference", 9, "°F", "K", 5),         # no offset
    ("temperature_difference", 10, "°C", "K", 10),
    ("expansion_coefficient", 1, "10⁻⁶/°F", "10⁻⁶/K", 1.8),
    ("expansion_coefficient", 23, "10⁻⁶/K", "1/K", 23e-6),
])
def test_known_conversions(category, x, src, dst, expected) -> None:
    assert result(category, x, src, dst) == pytest.approx(expected, rel=1e-5)


def test_every_unit_round_trips() -> None:
    for category in CATEGORIES.values():
        for unit in category.units:
            assert from_base(to_base(37.5, category, unit), category, unit) == pytest.approx(37.5), (category.key, unit.symbol)


def test_signed_quantities_allow_negative_values() -> None:
    assert result("force", -10, "kN", "N") == pytest.approx(-10000)  # compression
    assert result("temperature_difference", -18, "°F", "K") == pytest.approx(-10)


@pytest.mark.parametrize("category, x, src, dst, match", [
    ("length", -1, "m", "mm", "cannot be negative"),
    ("mass", -5, "kg", "lb", "cannot be negative"),
    ("temperature", -500, "°F", "K", "absolute zero"),
    ("force", 1, "N", "N·m", "not a force unit"),
    ("stress", None, "MPa", "psi", "required"),
    ("stress", float("inf"), "MPa", "psi", "finite"),
    ("luminosity", 1, "cd", "lm", "Unknown unit category"),
])
def test_invalid_input(category, x, src, dst, match) -> None:
    with pytest.raises(InputValidationError, match=match):
        convert_engineering_units(category, x, src, dst)


def test_result_shows_steps_and_engineering_limitations() -> None:
    r = convert_engineering_units("force", 1, "lbf", "N")
    assert r.details["steps"] and r.details["formula"]
    assert any("not a structural safety assessment" in text for text in r.limitations)


def test_catalogue_lists_every_category() -> None:
    assert set(catalogue()) == set(CATEGORIES)
