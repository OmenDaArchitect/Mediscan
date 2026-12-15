"""Turn SMILES text into an RDKit molecule, or explain why that is not possible."""

import re
import threading

from rdkit import Chem, rdBase
from rdkit.Chem.rdchem import Mol

from app.domain.exceptions import InvalidSmilesError
from app.utils.validation import clean_text

MAX_SMILES_LENGTH = 500
MAX_HEAVY_ATOMS = 250  # keeps drawing and calculation fast; larger molecules are out of scope

# RDKit reports parse errors through its error log rather than as exceptions, and also writes
# them to the C++ stderr stream, which would put user-submitted SMILES into the server log.
# CaptureErrorLog collects the messages for one call and keeps them out of stderr.
_capture_lock = threading.Lock()


def _messages(capture: rdBase.CaptureErrorLog) -> list[str]:
    text = capture.messages
    return [line for line in (text.splitlines() if isinstance(text, str) else list(text)) if line.strip()]


def _parse_without_sanitizing(smiles: str) -> tuple[Mol | None, list[str]]:
    with _capture_lock, rdBase.CaptureErrorLog() as capture:
        mol = Chem.MolFromSmiles(smiles, sanitize=False)
    return mol, _messages(capture)


def _explain_parse_error(messages: list[str]) -> str:
    """Pick the useful parts of RDKit's log, e.g. 'unclosed ring' and the error position."""
    reason, position = None, None
    for raw in messages:
        line = re.sub(r"^\[\d\d:\d\d:\d\d\]\s*", "", raw).strip()
        line = line.removeprefix("SMILES Parse Error:").strip()
        found = re.match(r"check for mistakes around position (\d+)", line)
        if found:
            position = int(found.group(1))
        elif reason is None and line and not line.startswith("Failed parsing"):
            reason = re.split(r" (?:for input|while parsing):", line)[0].strip()
    text = "The SMILES could not be read"
    if reason:
        text += f": {reason}"
    if position:
        text += f" (around character {position})"
    return text + ". Check atom symbols, brackets, parentheses and ring-closure numbers."


_PROBLEM_HINTS = {
    "AtomValenceException": "An atom has more bonds than its valence allows",
    "AtomKekulizeException": "An aromatic atom is not in a ring",
    "KekulizeException": "The aromatic ring cannot be given a valid pattern of single and double bonds",
}


def parse_smiles(raw: str | None) -> Mol:
    """Return a sanitised RDKit molecule. Raises InvalidSmilesError with a user-friendly message."""
    smiles = clean_text(raw, field="smiles", label="SMILES", max_length=MAX_SMILES_LENGTH, allow_internal_whitespace=False)

    mol, messages = _parse_without_sanitizing(smiles)
    if mol is None:
        raise InvalidSmilesError(_explain_parse_error(messages), field="smiles")

    with _capture_lock, rdBase.CaptureErrorLog():  # keep RDKit's own messages out of the server log
        problems = Chem.DetectChemistryProblems(mol)
        sanitize_error = None
        if not problems:
            try:
                Chem.SanitizeMol(mol)
            except Exception as exc:  # RDKit raises several exception types here
                sanitize_error = exc
    if problems:
        first = problems[0]
        hint = _PROBLEM_HINTS.get(first.GetType(), "The structure is not chemically valid")
        raise InvalidSmilesError(f"{hint} (RDKit: {first.Message()}).", field="smiles")

    if sanitize_error is not None:
        raise InvalidSmilesError(
            f"The structure is not chemically valid (RDKit: {sanitize_error}).", field="smiles"
        ) from sanitize_error

    heavy_atoms = mol.GetNumHeavyAtoms()
    if heavy_atoms == 0:
        raise InvalidSmilesError("The SMILES contains no heavy atoms (only hydrogen or nothing).", field="smiles")
    if heavy_atoms > MAX_HEAVY_ATOMS:
        raise InvalidSmilesError(
            f"The molecule has {heavy_atoms} heavy atoms; MEDISCAN CHEM supports up to {MAX_HEAVY_ATOMS}.",
            field="smiles",
        )
    return mol
