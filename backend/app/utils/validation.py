"""Reusable input validation helpers.

They raise InputValidationError with a clear message instead of silently fixing
bad input (PDF §8 rule 5).
"""

import math
import unicodedata

from app.domain.exceptions import InputValidationError


def clean_text(
    value: str | None,
    *,
    field: str,
    label: str,
    max_length: int,
    allow_internal_whitespace: bool = True,
) -> str:
    """Trim surrounding whitespace and reject empty, oversized or control-character input."""
    if value is None:
        raise InputValidationError(f"{label} is required.", field=field)
    text = value.strip()
    if not text:
        raise InputValidationError(f"{label} must not be empty.", field=field)
    if len(text) > max_length:
        raise InputValidationError(
            f"{label} is too long ({len(text)} characters; maximum {max_length}).", field=field
        )
    if any(unicodedata.category(ch) == "Cc" for ch in text):
        raise InputValidationError(f"{label} contains invisible control characters.", field=field)
    if not allow_internal_whitespace and any(ch.isspace() for ch in text):
        raise InputValidationError(f"{label} must not contain spaces or line breaks.", field=field)
    return text


def require_finite_number(
    value: float,
    *,
    field: str,
    label: str,
    minimum: float | None = None,
    maximum: float | None = None,
    allow_zero: bool = True,
) -> float:
    """Reject NaN, infinity, out-of-range values and (optionally) zero."""
    if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
        raise InputValidationError(f"{label} must be a finite number.", field=field)
    if not allow_zero and value == 0:
        raise InputValidationError(f"{label} must not be zero.", field=field)
    if minimum is not None and value < minimum:
        raise InputValidationError(f"{label} must be at least {minimum}.", field=field)
    if maximum is not None and value > maximum:
        raise InputValidationError(f"{label} must be at most {maximum}.", field=field)
    return float(value)
