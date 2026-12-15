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
    environment: str
    python_version: str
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
