"""Helpers shared by the calculator modules (LAB, ENGINEER): input checks, number formatting
and the result builder that packages a calculation as the shared ResultEnvelope."""

import math

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ModuleId, Provenance, ResultEnvelope
from app.services.history_service import utc_now_iso

SIGNIFICANT_FIGURES = 6


# ---- input checks ----------------------------------------------------------------------------

def number(value: float | None, *, field: str, label: str) -> float:
    """A required, finite number."""
    if value is None:
        raise InputValidationError(f"{label} is required.", field=field)
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise InputValidationError(f"{label} must be a finite number.", field=field)
    return float(value)


def positive(value: float | None, *, field: str, label: str) -> float:
    """A required number greater than zero."""
    result = number(value, field=field, label=label)
    if result <= 0:
        raise InputValidationError(f"{label} must be greater than zero.", field=field)
    return result


def non_negative(value: float | None, *, field: str, label: str) -> float:
    result = number(value, field=field, label=label)
    if result < 0:
        raise InputValidationError(f"{label} must not be negative.", field=field)
    return result


def exactly_one_unknown(values: dict[str, float | None], labels: dict[str, str]) -> str:
    """Return the key of the single missing value; reject zero or several unknowns."""
    missing = [key for key, value in values.items() if value is None]
    if len(missing) != 1:
        names = ", ".join(labels[key] for key in values)
        raise InputValidationError(
            f"Leave exactly one of these empty to solve for it: {names} "
            f"({'none' if not missing else len(missing)} empty).",
            field=missing[1] if len(missing) > 1 else None,
        )
    return missing[0]


# ---- formatting ------------------------------------------------------------------------------

def rounded(value: float) -> float:
    """Round to SIGNIFICANT_FIGURES for display; the calculation itself uses full precision."""
    if value == 0 or not math.isfinite(value):
        return value
    return float(f"{value:.{SIGNIFICANT_FIGURES}g}")


def fmt(value: float) -> str:
    """Number as text for formulas, e.g. 0.0125 or 1.5e-06."""
    return f"{value:.{SIGNIFICANT_FIGURES}g}"


def q(value: float, unit: str | None) -> str:
    """Quantity as text, e.g. '0.25 L'."""
    return f"{fmt(value)} {unit}" if unit else fmt(value)


# ---- result ----------------------------------------------------------------------------------

def calculation_result(
    *,
    module: ModuleId,
    source: str,
    calculator: str,
    title: str,
    summary: str,
    formula: str,
    steps: list[str],
    inputs: list[Metric],
    outputs: list[Metric],
    assumptions: list[str],
    warnings: list[str] | None = None,
    limitations: list[str] | None = None,
    extra_details: dict | None = None,
    extra_provenance: list[Provenance] | None = None,
) -> ResultEnvelope:
    """Package a calculation as the shared ResultEnvelope.

    Inputs are labelled "measured" (values the user entered) unless a metric is already marked
    "reference" (a looked-up value, which keeps its label so the two are never confused).
    """
    for metric in inputs:
        if metric.kind != "reference":
            metric.kind = "measured"
        metric.group = "Inputs"
    for metric in outputs:
        metric.group = metric.group or "Results"
    return ResultEnvelope(
        module=module,
        created_at=utc_now_iso(),
        title=title,
        summary=summary,
        metrics=outputs + inputs,
        warnings=warnings or [],
        assumptions=assumptions,
        limitations=limitations or [],
        provenance=[Provenance(source=source, detail=f"{title}: {formula}")] + (extra_provenance or []),
        details={"calculator": calculator, "formula": formula, "steps": steps, **(extra_details or {})},
    )
