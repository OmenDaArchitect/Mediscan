"""Concentration conversion between five clearly defined quantities.

    molarity            c  = mol solute / L solution
    molality            b  = mol solute / kg solvent
    mass concentration  γ  = g solute / L solution
    % w/v                  = g solute / 100 mL solution
    % w/w                  = g solute / 100 g solution

Method: express the input as the amount (n, mol) and mass (m, g) of solute in a reference
portion of solution: 1 L for volume-based quantities, 1000 g for mass-based ones. Switching
between the two portions uses the solution density ρ (g/mL): 1 L of solution weighs 1000·ρ g.

Molar mass M is needed whenever moles and grams are mixed, and always for molality.
Density ρ is needed whenever a volume-based and a mass-based quantity are mixed.
"""

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import fmt, lab_result, positive, q, rounded

QUANTITIES = {
    "molarity": {"label": "Molarity", "unit": "mol/L", "basis": "volume", "mole": True},
    "molality": {"label": "Molality", "unit": "mol/kg", "basis": "mass", "mole": True},
    "mass_concentration": {"label": "Mass concentration", "unit": "g/L", "basis": "volume", "mole": False},
    "percent_wv": {"label": "% w/v", "unit": "% w/v", "basis": "volume", "mole": False},
    "percent_ww": {"label": "% w/w", "unit": "% w/w", "basis": "mass", "mole": False},
}
MAX_DENSITY = 25.0  # g/mL; denser than any known substance, so larger values are typing errors

FORMULA_TEXT = {
    "molarity": "c = n / V(solution)",
    "molality": "b = n / m(solvent)",
    "mass_concentration": "γ = m(solute) / V(solution)",
    "percent_wv": "% w/v = m(solute) [g] / V(solution) [mL] × 100",
    "percent_ww": "% w/w = m(solute) / m(solution) × 100",
}


def needs_molar_mass(source: str, target: str) -> bool:
    return QUANTITIES[source]["mole"] != QUANTITIES[target]["mole"] or "molality" in (source, target)


def needs_density(source: str, target: str) -> bool:
    return QUANTITIES[source]["basis"] != QUANTITIES[target]["basis"]


def convert_concentration(
    value: float | None,
    from_quantity: str,
    to_quantity: str,
    molar_mass: float | None = None,
    density: float | None = None,
) -> ResultEnvelope:
    for field, key in (("from_quantity", from_quantity), ("to_quantity", to_quantity)):
        if key not in QUANTITIES:
            raise InputValidationError(f"Unknown quantity '{key}'. Use one of: {', '.join(QUANTITIES)}.", field=field)
    if from_quantity == to_quantity:
        raise InputValidationError("Choose two different quantities to convert between.", field="to_quantity")
    src, dst = QUANTITIES[from_quantity], QUANTITIES[to_quantity]

    x = positive(value, field="value", label=f"{src['label']} value")
    M = positive(molar_mass, field="molar_mass", label="Molar mass") if needs_molar_mass(from_quantity, to_quantity) else None
    rho = positive(density, field="density", label="Solution density") if needs_density(from_quantity, to_quantity) else None
    if rho is not None and rho > MAX_DENSITY:
        raise InputValidationError(f"A solution density of {fmt(rho)} g/mL is not physically plausible.", field="density")
    if from_quantity == "percent_ww" and x > 100:
        raise InputValidationError("% w/w cannot exceed 100.", field="value")

    steps: list[str] = []
    portion = "1 L of solution" if src["basis"] == "volume" else "1000 g of solution"

    # 1. Solute amount n (mol) and mass m (g) in the reference portion.
    n: float | None
    m: float | None
    if from_quantity == "molarity":
        n, m = x, (x * M if M else None)
        steps.append(f"In {portion}: n = {q(x, 'mol')}" + (f"; m = n × M = {fmt(x)} × {fmt(M)} = {q(m, 'g')}" if M and m else ""))
    elif from_quantity == "mass_concentration":
        m, n = x, (x / M if M else None)
        steps.append(f"In {portion}: m = {q(x, 'g')}" + (f"; n = m / M = {fmt(x)} / {fmt(M)} = {q(n, 'mol')}" if M and n else ""))
    elif from_quantity == "percent_wv":
        m = x * 10
        n = m / M if M else None
        steps.append(f"In {portion}: m = {fmt(x)} g per 100 mL × 10 = {q(m, 'g')}" + (f"; n = m / M = {q(n, 'mol')}" if n else ""))
    elif from_quantity == "percent_ww":
        m = x * 10
        n = m / M if M else None
        steps.append(f"In {portion}: m = {fmt(x)} g per 100 g × 10 = {q(m, 'g')}" + (f"; n = m / M = {q(n, 'mol')}" if n else ""))
    else:  # molality: n = b × m(solvent), m(solvent) = 1000 − n·M  →  n = 1000·b / (1000 + b·M)
        assert M is not None
        n = 1000 * x / (1000 + x * M)
        m = n * M
        steps.append(f"In {portion}: n = 1000·b / (1000 + b·M) = 1000 × {fmt(x)} / (1000 + {fmt(x)} × {fmt(M)}) = {q(n, 'mol')}; "
                     f"m = n × M = {q(m, 'g')}")

    # 2. Switch reference portion if the target uses the other basis.
    if rho is not None:
        if src["basis"] == "volume":
            factor = 1 / rho
            steps.append(f"1 L of solution weighs 1000 × ρ = {q(1000 * rho, 'g')}; scale to 1000 g of solution: × 1/ρ = × {fmt(factor)}")
        else:
            factor = rho
            steps.append(f"1000 g of solution occupies 1000 / ρ = {q(1000 / rho, 'mL')}; scale to 1 L of solution: × ρ = × {fmt(factor)}")
        n = n * factor if n is not None else None
        m = m * factor if m is not None else None
        steps.append("Scaled: " + "; ".join(t for t in (f"n = {q(n, 'mol')}" if n is not None else "", f"m = {q(m, 'g')}" if m is not None else "") if t))

    # 3. Physical check: the solute cannot outweigh the solution.
    if dst["basis"] == "mass" and m is not None and m >= 1000 and to_quantity == "molality":
        raise InputValidationError("These values leave no solvent (solute mass ≥ solution mass); check the inputs and density.", field="density" if rho else "value")
    if dst["basis"] == "mass" and m is not None and m > 1000:
        raise InputValidationError("The solute mass would exceed the solution mass; check the inputs and density.", field="density" if rho else "value")

    # 4. Target quantity.
    if to_quantity == "molarity":
        assert n is not None
        result = n
        steps.append(f"Molarity: c = n / 1 L = {q(result, 'mol/L')}")
    elif to_quantity == "mass_concentration":
        assert m is not None
        result = m
        steps.append(f"Mass concentration: γ = m / 1 L = {q(result, 'g/L')}")
    elif to_quantity == "percent_wv":
        assert m is not None
        result = m / 10
        steps.append(f"% w/v = m / 1000 mL × 100 = {fmt(m)} / 10 = {fmt(result)} % w/v")
    elif to_quantity == "percent_ww":
        assert m is not None
        result = m / 10
        steps.append(f"% w/w = m / 1000 g × 100 = {fmt(m)} / 10 = {fmt(result)} % w/w")
    else:
        assert n is not None and m is not None
        solvent_kg = (1000 - m) / 1000
        result = n / solvent_kg
        steps.append(f"Solvent mass = 1000 g − m = {q(1000 - m, 'g')}; molality b = n / m(solvent) = {fmt(n)} / {fmt(solvent_kg)} kg = {q(result, 'mol/kg')}")

    inputs = [Metric(key="value", label=src["label"], value=x, unit=src["unit"])]
    if M is not None:
        inputs.append(Metric(key="molar_mass", label="Molar mass", value=M, unit="g/mol"))
    if rho is not None:
        inputs.append(Metric(key="density", label="Solution density", value=rho, unit="g/mL"))
    outputs = [Metric(key="result", label=dst["label"], value=rounded(result), unit=dst["unit"])]

    assumptions = [
        "% w/v means grams of solute per 100 mL of final solution; % w/w means grams of solute per 100 g of solution.",
        "Molality refers to kilograms of solvent, molarity to litres of final solution.",
    ]
    if rho is not None:
        assumptions.append("The density is that of the solution (not the pure solvent) at the working temperature.")
    if M is not None:
        assumptions.append("The molar mass is that of the dissolved solute as specified.")

    return lab_result(
        calculator="concentration_conversion",
        title="Concentration conversion",
        summary=f"{q(x, src['unit'])} = {q(result, dst['unit'])}.",
        formula=f"{FORMULA_TEXT[from_quantity]}  →  {FORMULA_TEXT[to_quantity]}",
        steps=steps, inputs=inputs, outputs=outputs, assumptions=assumptions,
        limitations=["Volume-based concentrations change slightly with temperature because solution volume does."],
    )
