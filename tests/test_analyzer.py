import pytest

from app.analyzer import analyze_incident, heuristic_analysis
from app.schemas import AnalysisRequest


def test_heuristic_detects_crashloop() -> None:
    analysis = heuristic_analysis("pod=x status=CrashLoopBackOff restartCount=8")
    assert analysis.severity == "high"
    assert analysis.confidence > 0.5
    assert "CrashLoopBackOff" in analysis.evidence[0]


def test_heuristic_detects_kafka_lag() -> None:
    analysis = heuristic_analysis("group=a partition=1 lag=2048")
    assert analysis.severity == "medium"


@pytest.mark.asyncio
async def test_analysis_redacts_before_returning_evidence() -> None:
    request = AnalysisRequest(
        logs="2026-08-20 timeout calling 10.20.30.40 password=unsafe-value",
        source="application",
        engine="heuristic",
    )
    response = await analyze_incident(request, ollama=None, default_model="unused")  # type: ignore[arg-type]
    assert response.redactions == 2
    assert "10.20.30.40" not in " ".join(response.evidence)
    assert "unsafe-value" not in " ".join(response.evidence)
