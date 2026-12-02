"""Bounded research workflow contracts. Identity always comes from authentication."""
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StrictBool, field_validator


class ResearchContract(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True, allow_inf_nan=False)


class ResearchInput(ResearchContract):
    units: Literal["synthetic_normalized"] = "synthetic_normalized"
    normalized_signals: Annotated[list[list[float | None]], Field(min_length=48, max_length=48)]
    normalized_context: Annotated[list[float], Field(min_length=2, max_length=2)]

    @field_validator("normalized_signals", "normalized_context", mode="before")
    @classmethod
    def numbers_only(cls, value):
        def check(item):
            if isinstance(item, list):
                return all(check(x) for x in item)
            return item is None or (type(item) in (int, float))
        if not check(value):
            raise ValueError("Supply numbers or null missing observations, not strings or booleans.")
        return value

    @field_validator("normalized_signals")
    @classmethod
    def four_channels(cls, value):
        if any(len(row) != 4 for row in value):
            raise ValueError("Each observation must contain four normalized channels.")
        return value


class VerificationObservation(ResearchContract):
    source_type: Literal["SIMULATED_REFERENCE", "USER_SUPPLIED"]
    channel: Literal["temperature_proxy", "vibration_proxy", "current_proxy", "speed_proxy", "operating_context"]
    observation: str = Field(min_length=5, max_length=2000)
    provenance: str = Field(min_length=5, max_length=500)
    outcome: Literal["CORROBORATES", "DISPUTES", "INCONCLUSIVE"]
    reference_value: float | None = None

    @field_validator("reference_value", mode="before")
    @classmethod
    def reference_number(cls, value):
        if value is not None and type(value) not in (int, float):
            raise ValueError("Reference value must be a finite number in normalized research units.")
        return value


class VerificationRequest(ResearchContract):
    scenario_id: int = Field(ge=0, le=4, strict=True)
    verification: VerificationObservation


class EngineerReview(ResearchContract):
    observations: str = Field(min_length=5, max_length=2000)
    acknowledged: StrictBool

    @field_validator("acknowledged")
    @classmethod
    def require_review(cls, value):
        if not value:
            raise ValueError("Acknowledge the evidence and remaining uncertainty before saving.")
        return value


class InvestigationRequest(ResearchContract):
    request_id: UUID
    scenario_id: int = Field(ge=0, le=4, strict=True)
    verification: VerificationObservation | None = None
    review: EngineerReview
