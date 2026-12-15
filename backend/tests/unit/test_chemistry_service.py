"""MEDISCAN CHEM calculations against known molecules.

Reference values: formulas and average molecular weights match PubChem
(aspirin CID 2244: C9H8O4, 180.16 g/mol; caffeine CID 2519: C8H10N4O2, 194.19 g/mol).
H-bond counts use Lipinski's definitions (donors = NH + OH, acceptors = N + O).
LogP values are RDKit's Wildman–Crippen estimates, checked to two decimals.
"""

import subprocess
import sys
from pathlib import Path

import pytest

from app.domain.exceptions import InputValidationError
from app.services.chemistry.descriptors import calculate_descriptors
from app.services.chemistry.lipinski import evaluate_lipinski
from app.services.chemistry.parsing import parse_smiles
from app.services.chemistry.service import analyse_smiles

ASPIRIN = "CC(=O)Oc1ccccc1C(=O)O"
CAFFEINE = "Cn1c(=O)c2c(ncn2C)n(C)c1=O"


def metric(result, key):
    return next(m for m in result.metrics if m.key == key).value


def test_aspirin_descriptors() -> None:
    d = calculate_descriptors(parse_smiles(ASPIRIN))
    assert d.formula == "C9H8O4"
    assert d.molecular_weight == pytest.approx(180.159, abs=0.01)
    assert d.exact_mass == pytest.approx(180.0423, abs=0.001)
    assert d.logp == pytest.approx(1.31, abs=0.01)
    assert d.h_bond_donors == 1
    assert d.h_bond_acceptors == 4
    assert d.tpsa == pytest.approx(63.6, abs=0.1)
    assert d.rotatable_bonds == 2
    assert d.ring_count == 1


def test_caffeine_descriptors() -> None:
    d = calculate_descriptors(parse_smiles(CAFFEINE))
    assert d.formula == "C8H10N4O2"
    assert d.molecular_weight == pytest.approx(194.194, abs=0.01)
    assert d.logp == pytest.approx(-1.03, abs=0.01)
    assert d.h_bond_donors == 0
    assert d.h_bond_acceptors == 6
    assert d.ring_count == 2


def test_equivalent_smiles_give_the_same_canonical_form() -> None:
    a = calculate_descriptors(parse_smiles(ASPIRIN))
    b = calculate_descriptors(parse_smiles("OC(=O)c1ccccc1OC(C)=O"))
    assert a.canonical_smiles == b.canonical_smiles


def test_aspirin_meets_rule_of_five() -> None:
    lipinski = evaluate_lipinski(calculate_descriptors(parse_smiles(ASPIRIN)))
    assert lipinski.violations == 0
    assert lipinski.passes


def test_long_alkane_violates_two_rules() -> None:
    # Tetracontane C40H82: MW 563 g/mol (> 500) and very high LogP (> 5).
    lipinski = evaluate_lipinski(calculate_descriptors(parse_smiles("C" * 40)))
    failed = {rule.key for rule in lipinski.rules if not rule.passed}
    assert failed == {"molecular_weight", "logp"}
    assert lipinski.violations == 2
    assert not lipinski.passes


@pytest.mark.parametrize(
    ("smiles", "expected"),
    [
        ("C1CC", "unclosed ring"),
        ("CC(=O", "parenthes"),
        ("Xy", "could not be read"),
        ("C(C)(C)(C)(C)C", "more bonds than its valence"),
        ("c1cccc1", "aromatic"),
        ("", "must not be empty"),
        ("   ", "must not be empty"),
        ("CCO ethanol", "spaces"),
        ("[H][H]", "no heavy atoms"),
        ("C" * 501, "too long"),
    ],
)
def test_invalid_smiles_are_rejected_with_clear_messages(smiles: str, expected: str) -> None:
    # InvalidSmilesError is a kind of InputValidationError; basic text checks raise the parent class.
    with pytest.raises(InputValidationError) as info:
        parse_smiles(smiles)
    assert expected in str(info.value).lower()


def test_rdkit_messages_never_reach_the_server_log() -> None:
    # RDKit writes parse errors, including the submitted SMILES, straight to the process's stderr
    # and to Python logging. A separate process shows exactly what a server would print.
    script = (
        "import logging, sys\n"
        "logging.basicConfig(level=logging.DEBUG)\n"
        "from app.domain.exceptions import InputValidationError\n"
        "from app.services.chemistry.parsing import parse_smiles\n"
        "for smiles in sys.argv[1:]:\n"
        "    try:\n"
        "        parse_smiles(smiles)\n"
        "    except InputValidationError:\n"
        "        pass\n"
    )
    inputs = ["C1CC", "CC(=O", "Xy", "C(C)(C)(C)(C)C", "c1cccc1", "CC(=O)Oc1ccccc1C(=O)O"]
    backend_root = Path(__file__).resolve().parents[2]
    completed = subprocess.run(
        [sys.executable, "-c", script, *inputs], cwd=backend_root, capture_output=True, text=True, timeout=60
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stderr == ""
    assert completed.stdout == ""


def test_result_envelope_for_aspirin() -> None:
    result = analyse_smiles(ASPIRIN, "  Aspirin  ")
    assert result.module == "chemistry"
    assert result.title == "Aspirin"
    assert "meets all four" in result.summary
    assert metric(result, "formula") == "C9H8O4"
    assert metric(result, "molecular_weight") == pytest.approx(180.159, abs=0.001)
    assert metric(result, "lipinski_pass") is True
    assert result.details["structure_svg"].lstrip().startswith("<?xml")
    assert "<svg" in result.details["structure_svg"]
    assert [r["passed"] for r in result.details["lipinski"]["rules"]] == [True, True, True, True]
    assert result.warnings == []
    assert any(p.source == "RDKit" and p.version for p in result.provenance)


def test_salts_and_charges_produce_warnings() -> None:
    result = analyse_smiles("[Na+].[O-]C(=O)c1ccccc1")
    assert any("2 separate components" in w for w in result.warnings)
    assert analyse_smiles("C[N+](C)(C)C").warnings  # net charge +1
