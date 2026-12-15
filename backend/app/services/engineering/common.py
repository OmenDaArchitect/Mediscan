"""ENGINEER wrapper around the shared calculator helpers: adds the engineering limitations
(no safety verdicts, certification or approval) to every result."""

from app.schemas.common import Metric, Provenance, ResultEnvelope
from app.services.calculators.common import calculation_result

ENGINEERING_LIMITATIONS = [
    "Educational calculation only. It is not a structural safety assessment, design check, "
    "certification or engineering approval.",
    "Results are only as accurate as the values and units entered; check them before use.",
]


def eng_result(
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
    extra_provenance: list[Provenance] | None = None,
) -> ResultEnvelope:
    return calculation_result(
        module="engineering",
        source="MEDISCAN ENGINEER",
        calculator=calculator,
        title=title,
        summary=summary,
        formula=formula,
        steps=steps,
        inputs=inputs,
        outputs=outputs,
        assumptions=assumptions,
        warnings=warnings,
        limitations=(limitations or []) + ENGINEERING_LIMITATIONS,
        extra_details=extra_details,
        extra_provenance=extra_provenance,
    )
