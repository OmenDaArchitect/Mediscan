"""Solution preparation: mass of solute needed for a target molarity and volume.

    m = c × V × M        (c in mol/L, V in L, M in g/mol → m in g)
    with purity P %:     m_weighed = m / (P / 100)
"""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import fmt, lab_result, positive, q, rounded
from app.services.laboratory.units import CATEGORIES, get_unit, to_base, from_base

FORMULA = "m = c × V × M"


def solution_preparation(
    concentration: float | None,
    concentration_unit: str,
    volume: float | None,
    volume_unit: str,
    molar_mass: float | None,
    purity_percent: float | None = None,
    output_mass_unit: str = "g",
) -> ResultEnvelope:
    molar, vol, mass = CATEGORIES["molar_concentration"], CATEGORIES["volume"], CATEGORIES["mass"]
    c_unit = get_unit(molar, concentration_unit, field="concentration_unit")
    v_unit = get_unit(vol, volume_unit, field="volume_unit")
    m_unit = get_unit(mass, output_mass_unit, field="output_mass_unit")

    c = positive(concentration, field="concentration", label="Target concentration")
    v = positive(volume, field="volume", label="Final volume")
    molar_mass_g = positive(molar_mass, field="molar_mass", label="Molar mass")
    purity = 100.0 if purity_percent is None else positive(purity_percent, field="purity_percent", label="Purity")
    if purity > 100:
        raise InputValidationError("Purity cannot be more than 100 %.", field="purity_percent")

    c_mol_l = to_base(c, molar, c_unit)
    v_l = to_base(v, vol, v_unit)
    moles = c_mol_l * v_l
    pure_mass_g = moles * molar_mass_g
    weighed_mass_g = pure_mass_g / (purity / 100)
    result_mass = from_base(weighed_mass_g, mass, m_unit)

    steps = [
        f"Convert to base units: c = {q(c, c_unit.symbol)} = {q(c_mol_l, 'mol/L')}; V = {q(v, v_unit.symbol)} = {q(v_l, 'L')}",
        f"Amount of solute: n = c × V = {fmt(c_mol_l)} mol/L × {fmt(v_l)} L = {q(moles, 'mol')}",
        f"Mass of pure solute: m = n × M = {fmt(moles)} mol × {fmt(molar_mass_g)} g/mol = {q(pure_mass_g, 'g')}",
    ]
    if purity < 100:
        steps.append(f"Correct for purity: m_weighed = m ÷ ({fmt(purity)} / 100) = {q(weighed_mass_g, 'g')}")
    if m_unit.symbol != "g":
        steps.append(f"Express in {m_unit.symbol}: {q(weighed_mass_g, 'g')} = {q(result_mass, m_unit.symbol)}")

    inputs = [
        Metric(key="concentration", label="Target concentration", value=c, unit=c_unit.symbol),
        Metric(key="volume", label="Final volume", value=v, unit=v_unit.symbol),
        Metric(key="molar_mass", label="Molar mass", value=molar_mass_g, unit="g/mol"),
    ]
    if purity_percent is not None:  # only list purity as an input when the user entered it
        inputs.append(Metric(key="purity_percent", label="Purity", value=purity, unit="%"))
    outputs = [
        Metric(key="mass", label="Mass to weigh", value=rounded(result_mass), unit=m_unit.symbol,
               description="Mass of the reagent as supplied (corrected for purity)"),
        Metric(key="moles", label="Amount of solute", value=rounded(moles), unit="mol"),
    ]
    summary = (
        f"Weigh {q(result_mass, m_unit.symbol)} of solute and make up to {q(v, v_unit.symbol)} "
        f"to obtain {q(c, c_unit.symbol)}."
    )
    return lab_result(
        calculator="solution_preparation", title="Solution preparation", summary=summary, formula=FORMULA,
        steps=steps, inputs=inputs, outputs=outputs,
        assumptions=[
            "The solute is dissolved and the solution is made up to the final volume (volumetric flask), "
            "not added to that volume of solvent.",
            "The molar mass matches the exact form weighed (e.g. including water of hydration).",
            "Purity is the mass fraction of the active substance in the reagent (100 % if not given).",
        ],
    )
