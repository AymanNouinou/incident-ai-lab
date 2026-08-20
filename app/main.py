import json
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.analyzer import analyze_incident
from app.ollama_client import OllamaClient, OllamaUnavailableError
from app.schemas import AnalysisRequest, AnalysisResponse, SampleSummary


BASE_DIR = Path(__file__).resolve().parent.parent
STATIC_DIR = BASE_DIR / "app" / "static"
SAMPLES_DIR = BASE_DIR / "samples"

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen3:8b")
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "120"))

app = FastAPI(
    title="Incident AI Lab",
    version="0.1.0",
    description="Analyse locale et structurée de logs d'incidents synthétiques.",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
ollama = OllamaClient(OLLAMA_BASE_URL, OLLAMA_TIMEOUT)


def _sample_metadata() -> list[dict[str, str]]:
    metadata_path = SAMPLES_DIR / "index.json"
    return json.loads(metadata_path.read_text(encoding="utf-8"))


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "default_model": OLLAMA_MODEL}


@app.get("/api/samples", response_model=list[SampleSummary])
async def list_samples() -> list[SampleSummary]:
    return [SampleSummary(**item) for item in _sample_metadata()]


@app.get("/api/samples/{sample_id}")
async def get_sample(sample_id: str) -> dict[str, str]:
    samples = {item["id"]: item for item in _sample_metadata()}
    if sample_id not in samples:
        raise HTTPException(status_code=404, detail="Scénario introuvable")
    path = SAMPLES_DIR / f"{sample_id}.log"
    return {**samples[sample_id], "logs": path.read_text(encoding="utf-8")}


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze(request: AnalysisRequest) -> AnalysisResponse:
    try:
        return await analyze_incident(request, ollama, OLLAMA_MODEL)
    except OllamaUnavailableError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
