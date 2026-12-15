import math

import pytest

from app.domain.exceptions import InputValidationError
from app.utils.validation import clean_text, require_finite_number


def test_clean_text_trims_whitespace() -> None:
    assert clean_text("  CCO \n", field="smiles", label="SMILES", max_length=10) == "CCO"


@pytest.mark.parametrize("value", [None, "", "   ", "\n\t"])
def test_clean_text_rejects_missing_or_blank(value: str | None) -> None:
    with pytest.raises(InputValidationError) as error:
        clean_text(value, field="smiles", label="SMILES", max_length=10)
    assert error.value.field == "smiles"


def test_clean_text_rejects_too_long() -> None:
    with pytest.raises(InputValidationError, match="too long"):
        clean_text("C" * 11, field="smiles", label="SMILES", max_length=10)


def test_clean_text_rejects_control_characters() -> None:
    with pytest.raises(InputValidationError, match="control"):
        clean_text("C\x00C", field="smiles", label="SMILES", max_length=10)


def test_clean_text_can_forbid_internal_whitespace() -> None:
    with pytest.raises(InputValidationError, match="spaces"):
        clean_text("CC O", field="smiles", label="SMILES", max_length=10, allow_internal_whitespace=False)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf, True, "5"])
def test_require_finite_number_rejects_non_finite(bad: object) -> None:
    with pytest.raises(InputValidationError):
        require_finite_number(bad, field="x", label="X")  # type: ignore[arg-type]


def test_require_finite_number_range_and_zero() -> None:
    assert require_finite_number(2.5, field="x", label="X", minimum=0, maximum=10) == 2.5
    with pytest.raises(InputValidationError, match="at least"):
        require_finite_number(-1, field="x", label="X", minimum=0)
    with pytest.raises(InputValidationError, match="at most"):
        require_finite_number(11, field="x", label="X", maximum=10)
    with pytest.raises(InputValidationError, match="zero"):
        require_finite_number(0, field="x", label="X", allow_zero=False)
