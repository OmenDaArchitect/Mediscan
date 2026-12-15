"""Beer–Lambert law: A = ε · l · c, solving for whichever one value is left empty.

    A  absorbance (dimensionless)
    ε  molar absorption coefficient, L·mol⁻¹·cm⁻¹
    l  optical path length (entered in cm or mm, calculated in cm)
    c  concentration (entered in mol/L, mmol/L, µmol/L or nmol/L, calculated in mol/L)
"""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import exactly_one_unknown, fmt, lab_result, non_negative, positive, q, rounded
from app.services.laboratory.units import CATEGORIES, from_base, get_unit, to_base

FORMULA = "A = ε · l · c"
EPSILON_UNIT = "L·mol⁻¹·cm⁻¹"
LABELS = {"absorbance": "Absorbance A", "epsilon": "Molar absorption coefficient ε", "path_length": "Path length l", "concentration": "Concentration c"}
REARRANGED = {"absorbance": "A = ε · l · c", "epsilon": "ε = A / (l · c)", "path_length": "l = A / (ε · c)", "concentration": "c = A / (ε · l)"}
PATH_UNITS = ("cm", "mm")
HIGH_ABSORBANCE = 1.5  # above this, many spectrophotometers become non-linear (stray light)


def beer_lambert(
    absorbance: float | None,
    epsilon: float | None,
    path_length: float | None,
    path_length_unit: str,
    concentration: float | None,
    concentration_unit: str,
) -> ResultEnvelope:
    unknown = exactly_one_unknown(
        {"absorbance": absorbance, "epsilon": epsilon, "path_length": path_length, "concentration": concentration}, LABELS
    )
    length, molar = CATEGORIES["length"], CATEGORIES["molar_concentration"]
    if path_length_unit not in PATH_UNITS:
        raise InputValidationError("Path length must be in cm or mm.", field="path_length_unit")
    l_unit = get_unit(length, path_length_unit, field="path_length_unit")
    c_unit = get_unit(molar, concentration_unit, field="concentration_unit")

    # Solving for ε or l divides by A, so A must then be positive; c may be zero only when solving for A.
    A = None if unknown == "absorbance" else (
        positive(absorbance, field="absorbance", label="Absorbance") if unknown in ("epsilon", "path_length")
        else non_negative(absorbance, field="absorbance", label="Absorbance")
    )
    eps = None if unknown == "epsilon" else positive(epsilon, field="epsilon", label="Molar absorption coefficient")
    l_cm = None if unknown == "path_length" else to_base(positive(path_length, field="path_length", label="Path length"), length, l_unit) * 100
    c_mol = None if unknown == "concentration" else to_base(
        non_negative(concentration, field="concentration", label="Concentration") if unknown == "absorbance"
        else positive(concentration, field="concentration", label="Concentration"), molar, c_unit)

    if unknown == "absorbance":
        A = eps * l_cm * c_mol  # type: ignore[operator]
        substitution = f"A = {fmt(eps)} × {fmt(l_cm)} × {fmt(c_mol)} = {fmt(A)}"  # type: ignore[arg-type]
        answer, unit = A, None
    elif unknown == "epsilon":
        eps = A / (l_cm * c_mol)  # type: ignore[operator]
        substitution = f"ε = {fmt(A)} / ({fmt(l_cm)} × {fmt(c_mol)}) = {q(eps, EPSILON_UNIT)}"  # type: ignore[arg-type]
        answer, unit = eps, EPSILON_UNIT
    elif unknown == "path_length":
        l_cm = A / (eps * c_mol)  # type: ignore[operator]
        substitution = f"l = {fmt(A)} / ({fmt(eps)} × {fmt(c_mol)}) = {q(l_cm, 'cm')}"  # type: ignore[arg-type]
        answer, unit = from_base(l_cm / 100, length, l_unit), l_unit.symbol
    else:
        c_mol = A / (eps * l_cm)  # type: ignore[operator]
        substitution = f"c = {fmt(A)} / ({fmt(eps)} × {fmt(l_cm)}) = {q(c_mol, 'mol/L')}"  # type: ignore[arg-type]
        answer, unit = from_base(c_mol, molar, c_unit), c_unit.symbol

    assert A is not None and eps is not None and l_cm is not None and c_mol is not None
    steps = [
        f"Working units: l in cm, c in mol/L. Known: "
        + "; ".join(t for t in (
            f"A = {fmt(A)}" if unknown != "absorbance" else "",
            f"ε = {q(eps, EPSILON_UNIT)}" if unknown != "epsilon" else "",
            f"l = {q(l_cm, 'cm')}" if unknown != "path_length" else "",
            f"c = {q(c_mol, 'mol/L')}" if unknown != "concentration" else "",
        ) if t),
        f"Rearrange: {REARRANGED[unknown]}",
        f"Substitute: {substitution}",
    ]
    if unit not in (None, EPSILON_UNIT, "cm", "mol/L"):
        steps.append(f"Express in {unit}: {q(answer, unit)}")

    warnings = []
    if A > HIGH_ABSORBANCE:
        warnings.append(
            f"Absorbance {fmt(A)} is above {HIGH_ABSORBANCE}. Many spectrophotometers are no longer linear at high "
            "absorbance; consider diluting the sample."
        )

    entered = {
        "absorbance": (absorbance, None), "epsilon": (epsilon, EPSILON_UNIT),
        "path_length": (path_length, l_unit.symbol), "concentration": (concentration, c_unit.symbol),
    }
    inputs = [Metric(key=k, label=LABELS[k], value=v, unit=u) for k, (v, u) in entered.items() if k != unknown and v is not None]
    outputs = [Metric(key=unknown, label=LABELS[unknown], value=rounded(answer), unit=unit)]
    return lab_result(
        calculator="beer_lambert", title="Beer–Lambert law",
        summary=f"{LABELS[unknown]} = {q(answer, unit)}.",
        formula=FORMULA, steps=steps, inputs=inputs, outputs=outputs, warnings=warnings,
        assumptions=[
            "Monochromatic light at the wavelength for which ε applies.",
            "Absorbance has been blank-corrected (solvent and cuvette absorbance subtracted).",
            "The solution is dilute, clear and non-scattering, with no interactions that change ε.",
        ],
        limitations=["The law is linear only over a limited concentration range; verify with a calibration curve."],
    )
