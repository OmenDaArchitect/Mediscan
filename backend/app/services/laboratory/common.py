"""LAB wrapper around the shared calculator helpers (app/services/calculators/common.py).

Keeps the original LAB names (number, positive, fmt, q, lab_result, ...) working for the
LAB calculators and adds the LAB-specific limitations to every result.
"""

from app.schemas.common import Metric, ResultEnvelope
from app.services.calculators.common import (  # noqa: F401  (re-exported for existing imports)
    SIGNIFICANT_FIGURES,
    calculation_result,
    exactly_one_unknown,
    fmt,
    non_negative,
    number,
    positive,
    q,
    rounded,
)

LAB_LIMITATIONS = [
    "Results are only as accurate as the values entered; check units and significant figures before use.",
    "Educational calculation only. It does not replace validated laboratory procedures or calibrated instruments.",
]


def lab_result(
    *,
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
) -> ResultEnvelope:
    """Package a LAB calculation as the shared ResultEnvelope."""
    return calculation_result(
        module="laboratory",
        source="MEDISCAN LAB",
        calculator=calculator,
        title=title,
        summary=summary,
        formula=formula,
        steps=steps,
        inputs=inputs,
        outputs=outputs,
        assumptions=assumptions,
        warnings=warnings,
        limitations=(limitations or []) + LAB_LIMITATIONS,
        extra_details=extra_details,
    )
