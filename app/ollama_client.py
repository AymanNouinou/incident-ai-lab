import json

import httpx

from app.prompts import SYSTEM_PROMPT, build_user_prompt
from app.schemas import ModelAnalysis, Source


class OllamaUnavailableError(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str, timeout_seconds: float) -> None:
        self.base_url = base_url.rstrip("/")
        self.timeout_seconds = timeout_seconds

    async def analyze(self, logs: str, source: Source, model: str) -> ModelAnalysis:
        payload = {
            "model": model,
            "stream": False,
            "format": ModelAnalysis.model_json_schema(),
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": build_user_prompt(logs, source)},
            ],
            "options": {"temperature": 0.1, "num_ctx": 8192},
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds) as client:
                response = await client.post(f"{self.base_url}/api/chat", json=payload)
                response.raise_for_status()
        except httpx.HTTPError as exc:
            raise OllamaUnavailableError(
                "Ollama est indisponible. Vérifiez qu'il est démarré et que le modèle est installé."
            ) from exc

        try:
            content = response.json()["message"]["content"]
            return ModelAnalysis.model_validate(json.loads(content))
        except (KeyError, TypeError, ValueError, json.JSONDecodeError) as exc:
            raise OllamaUnavailableError(
                "Le modèle n'a pas retourné un diagnostic JSON valide."
            ) from exc
