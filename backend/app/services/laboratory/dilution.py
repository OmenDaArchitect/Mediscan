"""Dilution: C₁V₁ = C₂V₂, solving for whichever one value is left empty.

C₁ and C₂ must be the same kind of concentration (both molar or both mass-based).
A dilution can only lower the concentration, so C₂ ≤ C₁ and V₂ ≥ V₁.
"""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import exactly_one_unknown, fmt, lab_result, positive, q, rounded
from app.services.laboratory.units import CATEGORIES, CONCENTRATION_CATEGORIES, find_unit, from_base, get_unit, to_base

FORMULA = "C₁V₁ = C₂V₂"
LABELS = {"c1": "Stock concentration C₁", "v1": "Stock volume V₁", "c2": "Final concentration C₂", "v2": "Final volume V₂"}
SYMBOLS = {"c1": "C₁", "v1": "V₁", "c2": "C₂", "v2": "V₂"}
REARRANGED = {"c1": "C₁ = C₂V₂ / V₁", "v1": "V₁ = C₂V₂ / C₁", "c2": "C₂ = C₁V₁ / V₂", "v2": "V₂ = C₁V₁ / C₂"}


def dilution(
    c1: float | None, c1_unit: str,
    v1: float | None, v1_unit: str,
    c2: float | None, c2_unit: str,
    v2: float | None, v2_unit: str,
) -> ResultEnvelope:
    unknown = exactly_one_unknown({"c1": c1, "v1": v1, "c2": c2, "v2": v2}, LABELS)

    c1_cat, c1_u = find_unit(c1_unit, CONCENTRATION_CATEGORIES, field="c1_unit")
    c2_cat, c2_u = find_unit(c2_unit, CONCENTRATION_CATEGORIES, field="c2_unit")
    if c1_cat.key != c2_cat.key:
        raise InputValidationError(
            f"C₁ ({c1_u.symbol}) and C₂ ({c2_u.symbol}) must both be molar or both be mass concentrations.",
            field="c2_unit",
        )
    vol = CATEGORIES["volume"]
    v1_u = get_unit(vol, v1_unit, field="v1_unit")
    v2_u = get_unit(vol, v2_unit, field="v2_unit")
    base_c = c1_cat.base

    # Known values in base units (concentration base: mol/L or g/L; volume base: L).
    known = {}
    for key, value, cat, unit in (("c1", c1, c1_cat, c1_u), ("v1", v1, vol, v1_u), ("c2", c2, c2_cat, c2_u), ("v2", v2, vol, v2_u)):
        if key != unknown:
            known[key] = to_base(positive(value, field=key, label=LABELS[key]), cat, unit)

    if unknown == "c1":
        solved = known["c2"] * known["v2"] / known["v1"]
    elif unknown == "v1":
        solved = known["c2"] * known["v2"] / known["c1"]
    elif unknown == "c2":
        solved = known["c1"] * known["v1"] / known["v2"]
    else:
        solved = known["c1"] * known["v1"] / known["c2"]
    values = {**known, unknown: solved}

    if values["c2"] > values["c1"] * (1 + 1e-12):
        raise InputValidationError(
            "The final concentration C₂ cannot be higher than the stock concentration C₁: dilution only lowers concentration.",
            field="c2" if unknown != "c2" else "v2",
        )

    units = {"c1": c1_u, "v1": v1_u, "c2": c2_u, "v2": v2_u}
    cats = {"c1": c1_cat, "v1": vol, "c2": c2_cat, "v2": vol}
    answer = from_base(solved, cats[unknown], units[unknown])
    solvent_l = values["v2"] - values["v1"]
    solvent_out = from_base(solvent_l, vol, v2_u)
    factor = values["c1"] / values["c2"]

    sym = {"c1": base_c, "c2": base_c, "v1": "L", "v2": "L"}
    rhs = {
        "c1": f"{fmt(values['c2'])} × {fmt(values['v2'])} / {fmt(values['v1'])}",
        "v1": f"{fmt(values['c2'])} × {fmt(values['v2'])} / {fmt(values['c1'])}",
        "c2": f"{fmt(values['c1'])} × {fmt(values['v1'])} / {fmt(values['v2'])}",
        "v2": f"{fmt(values['c1'])} × {fmt(values['v1'])} / {fmt(values['c2'])}",
    }[unknown]
    steps = [
        "Convert known values to base units: "
        + "; ".join(f"{SYMBOLS[k]} = {q(values[k], sym[k])}" for k in ("c1", "v1", "c2", "v2") if k != unknown),
        f"Rearrange: {REARRANGED[unknown]}",
        f"Substitute: {SYMBOLS[unknown]} = {rhs} = {q(solved, sym[unknown])}",
    ]
    if units[unknown].symbol != sym[unknown]:
        steps.append(f"Express in {units[unknown].symbol}: {q(answer, units[unknown].symbol)}")
    steps.append(f"Solvent to add: V₂ − V₁ = {q(solvent_out, v2_u.symbol)}; dilution factor C₁/C₂ = {fmt(factor)}")

    inputs = [
        Metric(key=k, label=LABELS[k], value=v, unit=units[k].symbol)
        for k, v in (("c1", c1), ("v1", v1), ("c2", c2), ("v2", v2)) if k != unknown and v is not None
    ]
    outputs = [
        Metric(key=unknown, label=LABELS[unknown], value=rounded(answer), unit=units[unknown].symbol),
        Metric(key="solvent_volume", label="Diluent to add (V₂ − V₁)", value=rounded(solvent_out), unit=v2_u.symbol),
        Metric(key="dilution_factor", label="Dilution factor (C₁/C₂)", value=rounded(factor)),
    ]
    stock_text = q(from_base(values["v1"], vol, v1_u), v1_u.symbol)
    final_text = q(from_base(values["v2"], vol, v2_u), v2_u.symbol)
    summary = (
        f"{LABELS[unknown]} = {q(answer, units[unknown].symbol)}. "
        f"Dilute {stock_text} of stock to a final volume of {final_text} ({fmt(factor)}-fold dilution)."
    )
    return lab_result(
        calculator="dilution", title="Dilution", summary=summary, formula=FORMULA,
        steps=steps, inputs=inputs, outputs=outputs,
        assumptions=[
            "The amount of solute is unchanged by dilution (no reaction, precipitation or loss).",
            "V₂ is the final total volume after adding diluent; volumes are assumed additive.",
        ],
    )
