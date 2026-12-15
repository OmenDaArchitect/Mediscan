"""Request bodies for the MEDISCAN LAB calculators.

Numbers are optional at this level so that the calculators can reply with a clear, specific
message ("Final volume is required.") and so that "solve for" calculators can leave one empty.
"""

from typing import Literal

from pydantic import BaseModel, Field

Number = float | None


class SolutionPreparationRequest(BaseModel):
    concentration: Number = None
    concentration_unit: str = "mol/L"
    volume: Number = None
    volume_unit: str = "mL"
    molar_mass: Number = Field(default=None, description="g/mol")
    purity_percent: Number = Field(default=None, description="Reagent purity in %; 100 if omitted")
    output_mass_unit: str = "g"


class DilutionRequest(BaseModel):
    """Leave exactly one of c1, v1, c2, v2 empty (null) to solve for it."""

    c1: Number = None
    c1_unit: str = "mol/L"
    v1: Number = None
    v1_unit: str = "mL"
    c2: Number = None
    c2_unit: str = "mol/L"
    v2: Number = None
    v2_unit: str = "mL"


ConcentrationQuantity = Literal["molarity", "molality", "mass_concentration", "percent_wv", "percent_ww"]


class ConcentrationConversionRequest(BaseModel):
    value: Number = None
    from_quantity: ConcentrationQuantity
    to_quantity: ConcentrationQuantity
    molar_mass: Number = Field(default=None, description="g/mol; needed when moles and grams are mixed")
    density: Number = Field(default=None, description="Solution density in g/mL; needed between volume- and mass-based quantities")


class BeerLambertRequest(BaseModel):
    """Leave exactly one of absorbance, epsilon, path_length, concentration empty to solve for it."""

    absorbance: Number = None
    epsilon: Number = Field(default=None, description="L·mol⁻¹·cm⁻¹")
    path_length: Number = None
    path_length_unit: str = "cm"
    concentration: Number = None
    concentration_unit: str = "mol/L"


class ReplicateStatisticsRequest(BaseModel):
    values: list[float] = Field(default_factory=list)
    unit: str | None = None
    reference: Number = None


class UnitConversionRequest(BaseModel):
    category: str
    value: Number = None
    from_unit: str
    to_unit: str
