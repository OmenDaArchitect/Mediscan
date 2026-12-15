"""Replicate statistics: mean, sample standard deviation and relative standard deviation.

    mean   x̄ = Σxᵢ / n
    SD     s  = √( Σ(xᵢ − x̄)² / (n − 1) )      (sample standard deviation)
    %RSD      = s / |x̄| × 100
    % error   = (x̄ − reference) / reference × 100   (only if a reference value is given)
"""

import statistics

from app.domain.exceptions import InputValidationError
from app.schemas.common import Metric, ResultEnvelope
from app.services.laboratory.common import fmt, lab_result, number, q, rounded

MIN_VALUES = 2
MAX_VALUES = 1000
MAX_UNIT_LENGTH = 20


def replicate_statistics(values: list[float] | None, unit: str | None = None, reference: float | None = None) -> ResultEnvelope:
    if not values or len(values) < MIN_VALUES:
        raise InputValidationError(f"Enter at least {MIN_VALUES} replicate values.", field="values")
    if len(values) > MAX_VALUES:
        raise InputValidationError(f"Enter at most {MAX_VALUES} values.", field="values")
    data = [number(v, field="values", label=f"Value {i + 1}") for i, v in enumerate(values)]
    unit_text = (unit or "").strip() or None
    if unit_text and (len(unit_text) > MAX_UNIT_LENGTH or not unit_text.isprintable()):
        raise InputValidationError(f"The unit label must be at most {MAX_UNIT_LENGTH} printable characters.", field="unit")
    ref = None if reference is None else number(reference, field="reference", label="Reference value")
    if ref == 0:
        raise InputValidationError("The reference value must not be zero (it is the divisor of % error).", field="reference")

    n = len(data)
    mean = statistics.fmean(data)
    sd = statistics.stdev(data)  # sample SD, n − 1 denominator
    sem = sd / n**0.5
    warnings: list[str] = []
    if mean == 0:
        rsd = None
        warnings.append("%RSD is undefined because the mean is zero.")
    else:
        rsd = sd / abs(mean) * 100
    if n < 3:
        warnings.append("With only two replicates the standard deviation is a very rough estimate.")
    if len(set(data)) == 1:
        warnings.append("All values are identical, so the standard deviation is zero.")

    sum_sq = sum((x - mean) ** 2 for x in data)
    steps = [
        f"n = {n}; Σxᵢ = {fmt(sum(data))}",
        f"Mean: x̄ = {fmt(sum(data))} / {n} = {q(mean, unit_text)}",
        f"Σ(xᵢ − x̄)² = {fmt(sum_sq)}; s = √({fmt(sum_sq)} / {n - 1}) = {q(sd, unit_text)}",
        f"%RSD = {fmt(sd)} / |{fmt(mean)}| × 100 = {fmt(rsd)} %" if rsd is not None else "%RSD: undefined (mean is zero)",
        f"Standard error of the mean = s / √n = {q(sem, unit_text)}",
    ]
    outputs = [
        Metric(key="n", label="Number of values", value=n),
        Metric(key="mean", label="Mean", value=rounded(mean), unit=unit_text),
        Metric(key="sd", label="Sample standard deviation", value=rounded(sd), unit=unit_text,
               description="n − 1 in the denominator"),
        Metric(key="rsd", label="Relative standard deviation", value=None if rsd is None else rounded(rsd), unit="%"),
        Metric(key="sem", label="Standard error of the mean", value=rounded(sem), unit=unit_text),
        Metric(key="min", label="Minimum", value=min(data), unit=unit_text),
        Metric(key="max", label="Maximum", value=max(data), unit=unit_text),
    ]
    inputs = [Metric(key="values", label="Values", value=", ".join(fmt(x) for x in data), unit=unit_text)]
    if ref is not None:
        error = (mean - ref) / ref * 100
        steps.append(f"% error = ({fmt(mean)} − {fmt(ref)}) / {fmt(ref)} × 100 = {fmt(error)} %")
        outputs.append(Metric(key="percent_error", label="% error vs reference", value=rounded(error), unit="%"))
        inputs.append(Metric(key="reference", label="Reference value", value=ref, unit=unit_text))

    rsd_text = f", %RSD {fmt(rsd)} %" if rsd is not None else ""
    return lab_result(
        calculator="replicate_statistics", title="Replicate statistics",
        summary=f"Mean {q(mean, unit_text)}, SD {q(sd, unit_text)}{rsd_text} (n = {n}).",
        formula="x̄ = Σxᵢ/n;  s = √(Σ(xᵢ − x̄)²/(n − 1));  %RSD = s/|x̄| × 100",
        steps=steps, inputs=inputs, outputs=outputs, warnings=warnings,
        assumptions=[
            "The values are independent replicate measurements of the same quantity.",
            "The sample standard deviation (n − 1) is used because the replicates are a sample, not the whole population.",
        ],
        limitations=["No outlier test is applied; every value entered is included."],
    )
