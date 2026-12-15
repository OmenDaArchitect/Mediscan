"""Shared response schemas used across modules."""

from typing import Literal

from pydantic import BaseModel, Field


class ErrorDetail(BaseModel):
    code: str = Field(description="Machine-readable error code, e.g. INVALID_SMILES")
    message: str = Field(description="Human-readable explanation shown to the user")
    field: str | None = Field(default=None, description="Input field that caused the error")


class ErrorResponse(BaseModel):
    status: Literal["error"] = "error"
    error: ErrorDetail


class SystemStatus(BaseModel):
    status: Literal["ok"] = "ok"
    app: str
    version: str
    # Left out in production so the public API reveals less about the server.
    environment: str | None = None
    python_version: str | None = None
    server_time: str


FeatureStatus = Literal["implemented", "in_progress", "planned"]


class ModuleFeature(BaseModel):
    name: str
    description: str
    status: FeatureStatus


class ModuleInfo(BaseModel):
    id: Literal["health", "chemistry", "laboratory", "engineering"]
    name: str
    tagline: str
    description: str
    input_types: list[str]
    can_do: list[str]
    cannot_do: list[str]
    features: list[ModuleFeature]
    planned_phase: int
    disclaimer: str


# ---------------------------------------------------------------------------
# Shared analysis result format (used by every module)
# ---------------------------------------------------------------------------

ModuleId = Literal["health", "chemistry", "laboratory", "engineering"]

# Where a value comes from. Shown to users so they can tell a calculation from a
# looked-up reference value or a clearly labelled sample (PDF §14).
DataKind = Literal["measured", "calculated", "predicted", "reference", "sample"]


class Metric(BaseModel):
    key: str = Field(description="Stable identifier, e.g. molecular_weight")
    label: str = Field(description="Human-readable name")
    value: float | int | str | bool | None
    unit: str | None = Field(default=None, description="Unit symbol; None for dimensionless counts")
    kind: DataKind = "calculated"
    description: str | None = Field(default=None, description="Short explanation shown in a tooltip")
    group: str | None = Field(default=None, description="Optional section heading for display")


class Provenance(BaseModel):
    source: str
    detail: str | None = None
    version: str | None = None
    kind: DataKind = "calculated"
    url: str | None = None


class ResultEnvelope(BaseModel):
    """The one result shape every analysis endpoint returns."""

    status: Literal["success"] = "success"
    module: ModuleId
    analysis_id: str | None = Field(default=None, description="History record id, if saved")
    created_at: str
    title: str = Field(description="Short name of what was analysed")
    summary: str = Field(description="The main finding in one or two sentences")
    metrics: list[Metric] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    assumptions: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    provenance: list[Provenance] = Field(default_factory=list)
    details: dict = Field(default_factory=dict, description="Module-specific extras")


class HistoryItem(BaseModel):
    id: str
    module: ModuleId
    title: str
    summary: str
    input_summary: dict
    created_at: str


class HistoryList(BaseModel):
    items: list[HistoryItem]
    total: int


class DeleteResult(BaseModel):
    status: Literal["deleted"] = "deleted"
    deleted: int
