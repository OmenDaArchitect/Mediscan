"""MEDISCAN LAB calculators: textbook examples, round trips and invalid input.

Expected values are worked by hand from the stated formulas (or are exact definitions),
so the tests check the calculations rather than repeat them.
"""

import math

import pytest

from app.domain.exceptions import InputValidationError
from app.services.laboratory.beer_lambert import beer_lambert
from app.services.laboratory.concentration import convert_concentration
from app.services.laboratory.dilution import dilution
from app.services.laboratory.replicate_stats import replicate_statistics
from app.services.laboratory.solution_preparation import solution_preparation
from app.services.laboratory.unit_conversion import convert_units
from app.services.laboratory.units import CATEGORIES, from_base, to_base


# Displayed results are rounded to 6 significant figures, so comparisons use rel=1e-5.
def metric(result, key):
    return next(m for m in result.metrics if m.key == key)


def value(result, key):
    return metric(result, key).value


# ---- solution preparation ---------------------------------------------------------------------

def test_solution_preparation_nacl() -> None:
    # 0.1 mol/L × 0.250 L × 58.44 g/mol = 1.461 g
    r = solution_preparation(0.1, "mol/L", 250, "mL", 58.44)
    assert value(r, "mass") == pytest.approx(1.461)
    assert metric(r, "mass").unit == "g"
    assert value(r, "moles") == pytest.approx(0.025)
    assert r.module == "laboratory"
    assert r.details["formula"] == "m = c × V × M"
    assert any("0.025 mol × 58.44 g/mol = 1.461 g" in step for step in r.details["steps"])
    assert all(m.key != "purity_percent" for m in r.metrics)  # not entered, so not listed as an input


def test_solution_preparation_purity_and_output_unit() -> None:
    # 50 mmol/L × 100 mL × 180.16 g/mol = 0.9008 g pure; at 98 % purity → 0.919184 g = 919.184 mg
    r = solution_preparation(50, "mmol/L", 100, "mL", 180.16, purity_percent=98, output_mass_unit="mg")
    assert value(r, "mass") == pytest.approx(900.8 / 0.98, rel=1e-5)
    assert metric(r, "mass").unit == "mg"


@pytest.mark.parametrize("kwargs, field", [
    ({"concentration": 0}, "concentration"),
    ({"volume": -5}, "volume"),
    ({"molar_mass": None}, "molar_mass"),
    ({"purity_percent": 120}, "purity_percent"),
    ({"concentration_unit": "g/L"}, "concentration_unit"),
    ({"concentration": float("nan")}, "concentration"),
])
def test_solution_preparation_rejects_invalid_input(kwargs, field) -> None:
    args = {"concentration": 0.1, "concentration_unit": "mol/L", "volume": 1, "volume_unit": "L", "molar_mass": 58.44} | kwargs
    with pytest.raises(InputValidationError) as error:
        solution_preparation(**args)
    assert error.value.field == field


# ---- dilution ---------------------------------------------------------------------------------

def test_dilution_solves_each_unknown() -> None:
    # 1 M × 10 mL = 0.1 M × 100 mL
    full = {"c1": 1.0, "v1": 10.0, "c2": 0.1, "v2": 100.0}
    for unknown, expected in full.items():
        args = {k: (None if k == unknown else v) for k, v in full.items()}
        r = dilution(args["c1"], "mol/L", args["v1"], "mL", args["c2"], "mol/L", args["v2"], "mL")
        assert value(r, unknown) == pytest.approx(expected), unknown
        assert value(r, "solvent_volume") == pytest.approx(90)
        assert value(r, "dilution_factor") == pytest.approx(10)


def test_dilution_mixed_units_same_kind() -> None:
    # 1 mg/mL stock to 100 µg/mL in 50 mL → V₁ = 0.1 g/L × 0.05 L / 1 g/L = 5 mL
    r = dilution(1, "mg/mL", None, "mL", 100, "µg/mL", 50, "mL")
    assert value(r, "v1") == pytest.approx(5)


def test_dilution_rejects_concentrating_and_mixed_kinds() -> None:
    with pytest.raises(InputValidationError, match="cannot be higher"):
        dilution(0.1, "mol/L", 10, "mL", 1, "mol/L", None, "mL")
    with pytest.raises(InputValidationError, match="both be molar or both be mass"):
        dilution(1, "mol/L", 10, "mL", 1, "g/L", None, "mL")


@pytest.mark.parametrize("args", [
    (1, "mol/L", 10, "mL", 0.1, "mol/L", 100, "mL"),  # nothing to solve for
    (None, "mol/L", None, "mL", 0.1, "mol/L", 100, "mL"),  # two unknowns
    (1, "mol/L", 0, "mL", 0.1, "mol/L", None, "mL"),  # zero volume
])
def test_dilution_requires_exactly_one_positive_unknown(args) -> None:
    with pytest.raises(InputValidationError):
        dilution(*args)


# ---- concentration conversion -----------------------------------------------------------------

def test_saline_percent_wv_to_molarity() -> None:
    # 0.9 % w/v = 9 g/L; 9 / 58.44 = 0.154004 mol/L
    r = convert_concentration(0.9, "percent_wv", "molarity", molar_mass=58.44)
    assert value(r, "result") == pytest.approx(9 / 58.44, rel=1e-5)


def test_concentrated_hcl_percent_ww_to_molarity() -> None:
    # 37 % w/w, ρ 1.19 g/mL: 1 L weighs 1190 g → 440.3 g HCl → 440.3 / 36.46 = 12.0762 mol/L
    r = convert_concentration(37, "percent_ww", "molarity", molar_mass=36.46, density=1.19)
    assert value(r, "result") == pytest.approx(440.3 / 36.46, rel=1e-5)


def test_molality_to_molarity() -> None:
    # 1 mol/kg NaCl: per 1000 g solution n = 1000/(1000 + 58.44); per litre × ρ
    r = convert_concentration(1, "molality", "molarity", molar_mass=58.44, density=1.0369)
    assert value(r, "result") == pytest.approx(1000 / 1058.44 * 1.0369, rel=1e-5)


@pytest.mark.parametrize("source, target", [
    ("molarity", "molality"), ("molarity", "percent_ww"), ("mass_concentration", "molality"),
    ("percent_wv", "percent_ww"), ("molality", "percent_ww"), ("mass_concentration", "molarity"),
])
def test_conversions_round_trip(source, target) -> None:
    forward = value(convert_concentration(0.5, source, target, molar_mass=58.44, density=1.02), "result")
    back = value(convert_concentration(forward, target, source, molar_mass=58.44, density=1.02), "result")
    assert back == pytest.approx(0.5, rel=1e-5)


def test_conversion_requires_only_the_necessary_inputs() -> None:
    # g/L ↔ % w/v needs neither molar mass nor density
    assert value(convert_concentration(9, "mass_concentration", "percent_wv"), "result") == pytest.approx(0.9)
    with pytest.raises(InputValidationError) as error:
        convert_concentration(1, "molarity", "mass_concentration")
    assert error.value.field == "molar_mass"
    with pytest.raises(InputValidationError) as error:
        convert_concentration(10, "percent_wv", "percent_ww")
    assert error.value.field == "density"


def test_conversion_rejects_impossible_values() -> None:
    with pytest.raises(InputValidationError):
        convert_concentration(120, "percent_ww", "percent_wv", density=1.2)
    with pytest.raises(InputValidationError, match="solute mass"):  # 900 g/L in a 0.8 g/mL solution
        convert_concentration(900, "mass_concentration", "percent_ww", density=0.8)
    with pytest.raises(InputValidationError):
        convert_concentration(1, "molarity", "molarity")
    with pytest.raises(InputValidationError):
        convert_concentration(1, "molarity", "molality", molar_mass=58.44, density=40)


# ---- Beer–Lambert -----------------------------------------------------------------------------

def test_beer_lambert_nadh_each_unknown() -> None:
    # NADH at 340 nm: ε = 6220 L·mol⁻¹·cm⁻¹; 0.1 mmol/L in a 1 cm cell → A = 0.622
    assert value(beer_lambert(None, 6220, 1, "cm", 0.1, "mmol/L"), "absorbance") == pytest.approx(0.622)
    assert value(beer_lambert(0.622, None, 1, "cm", 0.1, "mmol/L"), "epsilon") == pytest.approx(6220)
    assert value(beer_lambert(0.622, 6220, None, "mm", 0.1, "mmol/L"), "path_length") == pytest.approx(10)
    r = beer_lambert(0.622, 6220, 10, "mm", None, "µmol/L")
    assert value(r, "concentration") == pytest.approx(100)
    assert metric(r, "concentration").unit == "µmol/L"


def test_beer_lambert_warns_at_high_absorbance() -> None:
    assert beer_lambert(None, 10000, 1, "cm", 0.0002, "mol/L").warnings  # A = 2
    assert not beer_lambert(None, 6220, 1, "cm", 0.1, "mmol/L").warnings


@pytest.mark.parametrize("args", [
    (0, None, 1, "cm", 1, "mol/L"),  # cannot derive ε from zero absorbance
    (-0.1, 6220, 1, "cm", None, "mol/L"),  # negative absorbance
    (0.5, 6220, 1, "m", None, "mol/L"),  # unsupported path unit
    (0.5, 6220, 1, "cm", 1, "mol/L"),  # no unknown
])
def test_beer_lambert_rejects_invalid_input(args) -> None:
    with pytest.raises(InputValidationError):
        beer_lambert(*args)


# ---- replicate statistics ---------------------------------------------------------------------

def test_replicate_statistics_known_values() -> None:
    # 10.1, 10.3, 9.9, 10.2, 10.0: mean 10.1; Σ(x − x̄)² = 0.1; s = √(0.1/4) = 0.158114
    r = replicate_statistics([10.1, 10.3, 9.9, 10.2, 10.0], "mg", reference=10.0)
    assert value(r, "mean") == pytest.approx(10.1)
    assert value(r, "sd") == pytest.approx(math.sqrt(0.025), rel=1e-5)
    assert value(r, "rsd") == pytest.approx(math.sqrt(0.025) / 10.1 * 100, rel=1e-5)
    assert value(r, "percent_error") == pytest.approx(1.0)
    assert value(r, "n") == 5
    assert metric(r, "mean").unit == "mg"


def test_replicate_statistics_edge_cases() -> None:
    zero_mean = replicate_statistics([-1, 1])
    assert value(zero_mean, "rsd") is None
    assert any("undefined" in w for w in zero_mean.warnings)
    identical = replicate_statistics([5, 5, 5])
    assert value(identical, "sd") == 0
    with pytest.raises(InputValidationError):
        replicate_statistics([1.0])
    with pytest.raises(InputValidationError):
        replicate_statistics([1.0, float("inf")])
    with pytest.raises(InputValidationError):
        replicate_statistics([1.0, 2.0], reference=0)


# ---- unit conversion --------------------------------------------------------------------------

@pytest.mark.parametrize("category, x, src, dst, expected", [
    ("mass", 1, "kg", "mg", 1e6),
    ("volume", 250, "µL", "mL", 0.25),
    ("volume", 1, "m³", "L", 1000),
    ("amount", 2.5, "mmol", "µmol", 2500),
    ("length", 1, "cm", "nm", 1e7),
    ("molar_concentration", 1, "mmol/L", "nmol/L", 1e6),
    ("mass_concentration", 1, "mg/mL", "g/L", 1),
    ("pressure", 1, "atm", "mmHg", 760),
    ("pressure", 1, "atm", "kPa", 101.325),
    ("pressure", 1, "psi", "Pa", 6894.757293168),
    ("temperature", 100, "°C", "°F", 212),
    ("temperature", -40, "°F", "°C", -40),
    ("temperature", 0, "K", "°C", -273.15),
])
def test_unit_conversion_known_values(category, x, src, dst, expected) -> None:
    assert value(convert_units(category, x, src, dst), "result") == pytest.approx(expected, rel=1e-5)


def test_unit_conversion_rejects_invalid_input() -> None:
    with pytest.raises(InputValidationError, match="absolute zero"):
        convert_units("temperature", -300, "°C", "K")
    with pytest.raises(InputValidationError, match="cannot be negative"):
        convert_units("mass", -1, "g", "mg")
    with pytest.raises(InputValidationError):
        convert_units("mass", 1, "g", "mL")  # wrong category
    with pytest.raises(InputValidationError):
        convert_units("energy", 1, "J", "cal")  # unknown category


def test_every_unit_round_trips() -> None:
    for category in CATEGORIES.values():
        for unit in category.units:
            assert from_base(to_base(12.5, category, unit), category, unit) == pytest.approx(12.5), unit.symbol
