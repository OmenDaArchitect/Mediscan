"""Request bodies for the MEDISCAN ENGINEER calculators and material comparison.

Numbers are optional here so that each calculator can reply with a specific message
("Force is required.") and so that "solve for" modes can leave the unknown empty.
"""

from pydantic import BaseModel, Field

from app.services.engineering.force_motion import KinematicsKnown
from app.services.engineering.force_motion import Mode as ForceMotionMode
from app.services.engineering.stress_strain import Mode as StressStrainMode
from app.services.engineering.stress_strain import Section
from app.services.engineering.thermal_expansion import Mode as ThermalMode
from app.services.engineering.work_power_torque import Mode as WorkPowerTorqueMode

Number = float | None


class EngineeringUnitConversionRequest(BaseModel):
    category: str
    value: Number = None
    from_unit: str
    to_unit: str


class StressStrainRequest(BaseModel):
    """stress: σ = F/A · strain: ε = ΔL/L₀ · hooke: E = σ/ε (leave one empty) · elongation: ΔL = F·L₀/(A·E)."""

    mode: StressStrainMode
    force: Number = None
    force_unit: str = "kN"
    section: Section = "circle"
    area: Number = None
    area_unit: str = "mm²"
    diameter: Number = None
    width: Number = None
    height: Number = None
    outer_diameter: Number = None
    inner_diameter: Number = None
    dimension_unit: str = "mm"
    original_length: Number = None
    delta_length: Number = None
    length_unit: str = "mm"
    stress: Number = None
    strain: Number = None
    modulus: Number = None
    stress_unit: str = "MPa"
    modulus_unit: str = "GPa"


class ForceMotionRequest(BaseModel):
    """newton: F = m·a (leave one empty) · weight: W = m·g₀ · kinematics: constant acceleration."""

    mode: ForceMotionMode
    force: Number = None
    force_unit: str = "N"
    mass: Number = None
    mass_unit: str = "kg"
    acceleration: Number = None
    acceleration_unit: str = "m/s²"
    known: KinematicsKnown = Field(default="uat", description="Which three quantities are known: u,a,t · u,v,a · u,v,t")
    initial_velocity: Number = None
    final_velocity: Number = None
    velocity_unit: str = "m/s"
    time: Number = None
    time_unit: str = "s"
    distance_unit: str = "m"


class WorkPowerTorqueRequest(BaseModel):
    mode: WorkPowerTorqueMode
    force: Number = None
    force_unit: str = "N"
    distance: Number = None
    distance_unit: str = "m"
    angle: Number = Field(default=None, description="Degrees, 0–180")
    mass: Number = None
    mass_unit: str = "kg"
    velocity: Number = None
    velocity_unit: str = "m/s"
    height: Number = None
    work: Number = None
    time: Number = None
    time_unit: str = "s"
    radius: Number = None
    torque: Number = None
    torque_unit: str = "N·m"
    angular_velocity: Number = None
    angular_velocity_unit: str = "rpm"
    energy_unit: str = "J"
    power_unit: str = "W"


class ThermalExpansionRequest(BaseModel):
    """Give either delta_t, or t1 and t2."""

    mode: ThermalMode
    alpha: Number = None
    alpha_unit: str = "10⁻⁶/K"
    original_length: Number = None
    length_unit: str = "mm"
    delta_length: Number = None
    result_length_unit: str = "mm"
    original_volume: Number = None
    volume_unit: str = "cm³"
    delta_t: Number = None
    delta_t_unit: str = "K"
    t1: Number = None
    t2: Number = None
    temperature_unit: str = "°C"


class MaterialComparisonRequest(BaseModel):
    material_ids: list[str] = Field(default_factory=list, description="2–6 material ids")
    properties: list[str] | None = Field(default=None, description="Property keys; all if omitted")
