"""Run a complete MEDISCAN CHEM analysis and package it as the shared ResultEnvelope."""

import rdkit

from app.schemas.common import Metric, Provenance, ResultEnvelope
from app.services.chemistry.depiction import draw_svg
from app.services.chemistry.descriptors import MolecularDescriptors, calculate_descriptors
from app.services.chemistry.lipinski import LipinskiResult, evaluate_lipinski
from app.services.chemistry.parsing import parse_smiles
from app.services.history_service import utc_now_iso

MAX_NAME_LENGTH = 100

ASSUMPTIONS = [
    "The SMILES describes the complete structure to analyse, including any salts or counter-ions.",
    "Hydrogen atoms not written in the SMILES are added implicitly according to normal valences.",
    "H-bond donors and acceptors use Lipinski's definitions: donors = NH + OH groups, acceptors = N + O atoms.",
    "LogP is the Wildman–Crippen atom-contribution estimate for the neutral structure as written.",
]

LIMITATIONS = [
    "All descriptors are computational estimates; experimental values may differ.",
    "The Rule of Five is a rule of thumb for oral absorption. It does not prove efficacy, safety or drug suitability.",
    "The Rule of Five does not apply well to natural products, antibiotics or compounds taken up by active transport.",
    "The 2D drawing shows connectivity only; it is not a 3D conformation.",
]


def _clean_name(name: str | None) -> str | None:
    if name is None:
        return None
    cleaned = " ".join(name.split())[:MAX_NAME_LENGTH]
    return cleaned or None


def _metrics(d: MolecularDescriptors, lipinski: LipinskiResult) -> list[Metric]:
    core = "Core descriptors"
    extended = "Extended descriptors"
    rule = "Lipinski Rule of Five"
    return [
        Metric(key="formula", label="Molecular formula", value=d.formula, group=core,
               description="Hill-order formula including implicit hydrogens"),
        Metric(key="molecular_weight", label="Molecular weight", value=round(d.molecular_weight, 3), unit="g/mol", group=core,
               description="Average molecular weight from standard atomic weights"),
        Metric(key="exact_mass", label="Monoisotopic mass", value=round(d.exact_mass, 4), unit="Da", group=core,
               description="Mass using the most abundant isotope of each element"),
        Metric(key="logp", label="LogP (Crippen)", value=round(d.logp, 2), kind="predicted", group=core,
               description="Estimated octanol/water partition coefficient (lipophilicity)"),
        Metric(key="h_bond_donors", label="H-bond donors", value=d.h_bond_donors, group=core,
               description="Number of NH and OH groups (Lipinski definition)"),
        Metric(key="h_bond_acceptors", label="H-bond acceptors", value=d.h_bond_acceptors, group=core,
               description="Number of nitrogen and oxygen atoms (Lipinski definition)"),
        Metric(key="tpsa", label="Topological polar surface area", value=round(d.tpsa, 2), unit="Å²", group=extended,
               description="Polar surface area from fragment contributions (Ertl et al.)"),
        Metric(key="rotatable_bonds", label="Rotatable bonds", value=d.rotatable_bonds, group=extended),
        Metric(key="ring_count", label="Rings", value=d.ring_count, group=extended),
        Metric(key="heavy_atoms", label="Heavy atoms", value=d.heavy_atoms, group=extended,
               description="Atoms other than hydrogen"),
        Metric(key="lipinski_violations", label="Rule violations", value=lipinski.violations, group=rule,
               description="Number of the four limits that are exceeded"),
        Metric(key="lipinski_pass", label="Meets Rule of Five", value=lipinski.passes, group=rule,
               description="Yes when no more than one limit is exceeded"),
    ]


def _warnings(d: MolecularDescriptors) -> list[str]:
    warnings = []
    if d.fragment_count > 1:
        warnings.append(
            f"The input contains {d.fragment_count} separate components (for example a salt). "
            "Descriptors are calculated for all components together."
        )
    if d.formal_charge != 0:
        warnings.append(
            f"The structure has a net formal charge of {d.formal_charge:+d}. "
            "LogP and H-bond counts describe the structure exactly as written, not a neutral form."
        )
    return warnings


def _summary(name: str, lipinski: LipinskiResult, d: MolecularDescriptors) -> str:
    if lipinski.violations == 0:
        verdict = "meets all four Lipinski Rule of Five limits"
    elif lipinski.passes:
        verdict = "exceeds one Lipinski limit, which the Rule of Five still allows"
    else:
        verdict = f"exceeds {lipinski.violations} of the four Lipinski limits, so it does not meet the Rule of Five"
    return f"{name} ({d.formula}, {d.molecular_weight:.2f} g/mol) {verdict}."


def analyse_smiles(smiles: str | None, name: str | None = None) -> ResultEnvelope:
    """Validate SMILES and calculate descriptors. Raises InvalidSmilesError for bad input."""
    mol = parse_smiles(smiles)
    descriptors = calculate_descriptors(mol)
    lipinski = evaluate_lipinski(descriptors)
    label = _clean_name(name) or descriptors.canonical_smiles

    return ResultEnvelope(
        module="chemistry",
        created_at=utc_now_iso(),
        title=label,
        summary=_summary(label, lipinski, descriptors),
        metrics=_metrics(descriptors, lipinski),
        warnings=_warnings(descriptors),
        assumptions=list(ASSUMPTIONS),
        limitations=list(LIMITATIONS),
        provenance=[
            Provenance(source="RDKit", version=rdkit.__version__, detail="SMILES parsing, descriptors and 2D depiction"),
            Provenance(source="Wildman & Crippen (1999)", detail="J. Chem. Inf. Comput. Sci. 39, 868–873 — LogP method", kind="reference"),
            Provenance(source="Lipinski et al. (1997)", detail="Adv. Drug Deliv. Rev. 23, 3–25 — Rule of Five", kind="reference"),
        ],
        details={
            "input_smiles": smiles.strip() if smiles else "",
            "canonical_smiles": descriptors.canonical_smiles,
            "structure_svg": draw_svg(mol),
            "lipinski": {
                "violations": lipinski.violations,
                "passes": lipinski.passes,
                "rules": [
                    {"key": r.key, "label": r.label, "value": round(r.value, 3), "limit": r.limit, "unit": r.unit, "passed": r.passed}
                    for r in lipinski.rules
                ],
            },
        },
    )
