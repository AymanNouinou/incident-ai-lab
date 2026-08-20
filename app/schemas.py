from typing import Literal

from pydantic import BaseModel, Field


Severity = Literal["low", "medium", "high", "critical"]
Engine = Literal["ollama", "heuristic"]
Source = Literal["kubernetes", "kafka", "application", "generic"]


class AnalysisRequest(BaseModel):
    logs: str = Field(min_length=10, max_length=30_000)
    source: Source = "generic"
    engine: Engine = "ollama"
    model: str | None = Field(default=None, max_length=100)


class ModelAnalysis(BaseModel):
    severity: Severity
    summary: str = Field(min_length=1, max_length=800)
    probable_causes: list[str] = Field(min_length=1, max_length=6)
    evidence: list[str] = Field(min_length=1, max_length=8)
    recommended_actions: list[str] = Field(min_length=1, max_length=8)
    confidence: float = Field(ge=0, le=1)


class AnalysisResponse(ModelAnalysis):
    engine: Engine
    model: str | None
    duration_ms: int = Field(ge=0)
    redactions: int = Field(ge=0)


class SampleSummary(BaseModel):
    id: str
    title: str
    source: Source
    description: str
