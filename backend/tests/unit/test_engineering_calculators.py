"""ENGINEER calculators: expected values are worked by hand from the stated formulas.

Displayed results keep 6 significant figures, hence rel=1e-5.
"""

import math
import re

import pytest

from app.domain.exceptions import InputValidationError
from app.services.engineering.common import ENGINEERING_LIMITATIONS
from app.services.engineering.force_motion import force_motion
from app.services.engineering.stress_strain import stress_strain
from app.services.engineering.thermal_expansion import thermal_expansion
from app.services.engineering.work_power_torque import work_power_torque


def value(result, key):
    return next(m.value for m in result.metrics if m.key == key and m.group != "Inputs")


def approx(x):
    return pytest.approx(x, rel=1e-5)


# ---------------------------------------------------------------- stress and strain
def test_stress_round_bar():
    r = stress_strain("stress", force=10, force_unit="kN", section="circle", diameter=10)
    assert value(r, "area") == approx(math.pi * 25)              # mm²
    assert value(r, "stress") == approx(10_000 / (math.pi * 25))  # N/mm² = MPa
    assert "tensile" in r.summary


def test_stress_rectangle_and_direct_area():
    r = stress_strain("stress", force=12, force_unit="kN", section="rectangle", width=20, height=30)
    assert value(r, "stress") == approx(20)
    r = stress_strain("stress", force=1000, force_unit="N", section="area", area=1, area_unit="cm²", stress_unit="kPa")
    assert value(r, "stress") == approx(10_000)


def test_compressive_stress_in_tube():
    r = stress_strain("stress", force=-50, section="tube", outer_diameter=60, inner_diameter=50)
    area = math.pi / 4 * (60**2 - 50**2)
    assert value(r, "area") == approx(area)
    assert value(r, "stress") == approx(-50_000 / area)
    assert "compressive" in r.summary


def test_strain_and_large_strain_warning():
    r = stress_strain("strain", original_length=500, delta_length=0.25)
    assert value(r, "strain") == approx(0.0005)
    assert r.warnings == []
    r = stress_strain("strain", original_length=100, delta_length=2)
    assert value(r, "strain") == approx(0.02)
    assert r.warnings


@pytest.mark.parametrize("given, unknown, expected", [
    ({"stress": 250, "strain": 0.00125}, "modulus", 200),        # GPa
    ({"strain": 0.001, "modulus": 200}, "stress", 200),          # MPa
    ({"stress": 100, "modulus": 200}, "strain", 0.0005),
])
def test_hooke_solves_any_one(given, unknown, expected):
    assert value(stress_strain("hooke", **given), unknown) == approx(expected)


def test_elongation():
    r = stress_strain("elongation", force=10, force_unit="kN", section="circle", diameter=10,
                      original_length=1000, modulus=200)
    expected = 10_000 * 1.0 / (math.pi * 0.005**2 * 200e9) * 1000  # mm
    assert value(r, "delta_length") == approx(expected)


@pytest.mark.parametrize("kwargs, field", [
    ({"mode": "stress", "force": 0, "section": "circle", "diameter": 10}, "force"),
    ({"mode": "stress", "force": 1, "section": "circle", "diameter": -1}, "diameter"),
    ({"mode": "stress", "force": 1, "section": "tube", "outer_diameter": 50, "inner_diameter": 50}, "inner_diameter"),
    ({"mode": "strain", "original_length": 10, "delta_length": -10}, "delta_length"),
    ({"mode": "hooke", "stress": 100, "strain": -0.001}, "strain"),
    ({"mode": "hooke", "stress": 100}, None),
])
def test_stress_strain_rejects_invalid(kwargs, field):
    with pytest.raises(InputValidationError) as err:
        stress_strain(**kwargs)
    if field:
        assert err.value.field == field


# ---------------------------------------------------------------- force and motion
def test_newton_second_law():
    assert value(force_motion("newton", mass=1200, acceleration=2.5), "force") == approx(3000)
    assert value(force_motion("newton", force=3000, acceleration=2.5), "mass") == approx(1200)
    assert value(force_motion("newton", force=3, force_unit="kN", mass=1200), "acceleration") == approx(2.5)


def test_newton_mass_needs_same_sign():
    with pytest.raises(InputValidationError):
        force_motion("newton", force=-10, acceleration=2)


def test_weight_uses_standard_gravity():
    assert value(force_motion("weight", mass=75), "weight") == approx(75 * 9.80665)


def test_kinematics_uat():
    r = force_motion("kinematics", known="uat", initial_velocity=0, acceleration=2, time=5)
    assert value(r, "final_velocity") == approx(10)
    assert value(r, "displacement") == approx(25)


def test_kinematics_braking_uva():
    r = force_motion("kinematics", known="uva", initial_velocity=100, final_velocity=0,
                     velocity_unit="km/h", acceleration=-5)
    u = 100 / 3.6
    assert value(r, "time") == approx(u / 5)
    assert value(r, "displacement") == approx(u**2 / 10)


def test_kinematics_uvt():
    r = force_motion("kinematics", known="uvt", initial_velocity=0, final_velocity=100,
                     velocity_unit="km/h", time=10)
    assert value(r, "acceleration") == approx(100 / 3.6 / 10)
    assert value(r, "displacement") == approx(100 / 3.6 / 2 * 10)


def test_kinematics_rejects_impossible_time():
    with pytest.raises(InputValidationError):   # accelerating away from v = 0
        force_motion("kinematics", known="uva", initial_velocity=10, final_velocity=0, acceleration=2)
    with pytest.raises(InputValidationError):
        force_motion("kinematics", known="uat", initial_velocity=0, acceleration=1, time=0)


# ---------------------------------------------------------------- work, energy, power, torque
def test_work_at_angle_and_perpendicular():
    assert value(work_power_torque("work", force=100, distance=10, angle=60), "work") == approx(500)
    assert value(work_power_torque("work", force=100, distance=10, angle=90), "work") == 0
    r = work_power_torque("work", force=100, distance=10, angle=180)
    assert value(r, "work") == approx(-1000)
    assert r.warnings


def test_energies():
    assert value(work_power_torque("kinetic_energy", mass=1000, velocity=20, energy_unit="kJ"), "kinetic_energy") == approx(200)
    assert value(work_power_torque("potential_energy", mass=10, height=5), "potential_energy") == approx(490.3325)


def test_power():
    assert value(work_power_torque("power_from_work", work=1000, time=4), "power") == approx(250)
    assert value(work_power_torque("power_from_force", force=500, velocity=2, power_unit="hp"), "power") == approx(1000 / 745.69987158227)


def test_torque_and_rotational_power():
    assert value(work_power_torque("torque", force=50, radius=0.3), "torque") == approx(15)
    assert value(work_power_torque("torque", force=50, radius=0.3, angle=30), "torque") == approx(7.5)
    assert value(work_power_torque("rotational_power", torque=15, angular_velocity=3000), "power") == approx(15 * 2 * math.pi * 50)


@pytest.mark.parametrize("kwargs", [
    {"mode": "work", "force": 10, "distance": 1, "angle": 200},
    {"mode": "kinetic_energy", "mass": -1, "velocity": 2},
    {"mode": "power_from_work", "work": 10, "time": 0},
    {"mode": "torque", "force": 10, "radius": 0},
    {"mode": "unknown"},
])
def test_work_power_torque_rejects_invalid(kwargs):
    with pytest.raises(InputValidationError):
        work_power_torque(**kwargs)


# ---------------------------------------------------------------- thermal expansion
def test_linear_expansion():
    r = thermal_expansion("linear", alpha=12, original_length=1000, delta_t=50)
    assert value(r, "delta_length") == approx(0.6)
    assert value(r, "final_length") == approx(1000.6)


def test_linear_contraction_from_two_temperatures():
    r = thermal_expansion("linear", alpha=23, original_length=2, length_unit="m", t1=20, t2=-10)
    assert value(r, "delta_length") == approx(-1.38)
    assert "decreases" in r.summary


def test_fahrenheit_difference_and_coefficient():
    # 90 °F difference = 50 K; 6.66667 × 10⁻⁶/°F = 12 × 10⁻⁶/K
    r = thermal_expansion("linear", alpha=12 / 1.8, alpha_unit="10⁻⁶/°F", original_length=1000,
                          delta_t=90, delta_t_unit="°F")
    assert value(r, "delta_length") == approx(0.6)


def test_volume_expansion():
    r = thermal_expansion("volume", alpha=12, original_volume=1000, delta_t=100)
    assert value(r, "delta_volume") == approx(3.6)


def test_coefficient_from_measurement():
    r = thermal_expansion("coefficient", original_length=1000, delta_length=0.6, delta_t=50)
    assert value(r, "alpha") == approx(12)


@pytest.mark.parametrize("kwargs, field", [
    ({"alpha": 12, "original_length": 1000, "delta_t": 0}, "delta_t"),
    ({"alpha": 12, "original_length": 0, "delta_t": 10}, "original_length"),
    ({"alpha": 5000, "original_length": 1000, "delta_t": 10}, "alpha"),
    ({"alpha": 12, "original_length": 1000, "t1": -300, "t2": 20}, "t1"),
    ({"alpha": 12, "original_length": 1000, "delta_t": 5, "t1": 0, "t2": 5}, "delta_t"),
])
def test_thermal_expansion_rejects_invalid(kwargs, field):
    with pytest.raises(InputValidationError) as err:
        thermal_expansion("linear", **kwargs)
    assert err.value.field == field


# ---------------------------------------------------------------- no safety verdicts
VERDICT = re.compile(r"\b(safe|unsafe|approved|certified|compliant|passes|fails|adequate|acceptable)\b", re.I)

SAMPLES = [
    stress_strain("stress", force=10, section="circle", diameter=10),
    stress_strain("strain", original_length=100, delta_length=2),
    stress_strain("hooke", stress=250, strain=0.00125),
    stress_strain("elongation", force=10, section="circle", diameter=10, original_length=1000, modulus=200),
    force_motion("newton", mass=1, acceleration=1),
    force_motion("weight", mass=1),
    force_motion("kinematics", known="uat", initial_velocity=0, acceleration=1, time=1),
    work_power_torque("work", force=1, distance=1, angle=180),
    work_power_torque("rotational_power", torque=1, angular_velocity=1),
    thermal_expansion("linear", alpha=-1, original_length=1, delta_t=1),
    thermal_expansion("coefficient", original_length=1, delta_length=0.001, delta_t=1),
]


@pytest.mark.parametrize("result", SAMPLES, ids=lambda r: r.title)
def test_results_make_no_safety_verdict_and_carry_disclaimer(result):
    text = [result.summary, *result.warnings, *result.assumptions, *result.details["steps"],
            *(m.label for m in result.metrics)]
    for line in text:
        assert not VERDICT.search(line), line
    assert result.module == "engineering"
    for disclaimer in ENGINEERING_LIMITATIONS:
        assert disclaimer in result.limitations
    assert result.provenance and result.details["formula"]
