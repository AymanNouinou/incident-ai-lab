import re
import time

from app.ollama_client import OllamaClient
from app.redaction import redact_sensitive_data
from app.schemas import AnalysisRequest, AnalysisResponse, ModelAnalysis


def _matching_lines(logs: str, patterns: tuple[str, ...], limit: int = 4) -> list[str]:
    matches: list[str] = []
    for line in logs.splitlines():
        if any(re.search(pattern, line, re.I) for pattern in patterns):
            matches.append(line.strip()[:300])
        if len(matches) == limit:
            break
    return matches


def heuristic_analysis(logs: str) -> ModelAnalysis:
    rules = (
        (
            (r"outofmemory|oomkilled|exit code 137",),
            "critical",
            "Un processus semble avoir été arrêté pour dépassement de mémoire.",
            ["Limite mémoire trop basse", "Fuite mémoire ou pic de charge"],
            [
                "Vérifier la cause de terminaison et les événements du workload",
                "Comparer l'utilisation mémoire aux requests et limits",
                "Examiner l'évolution de la mémoire avant le redémarrage",
            ],
        ),
        (
            (r"crashloopbackoff|back-off restarting|failed container",),
            "high",
            "Un conteneur redémarre en boucle après un échec.",
            ["Échec du processus au démarrage", "Configuration ou dépendance indisponible"],
            [
                "Consulter les logs du précédent conteneur",
                "Vérifier les événements, probes et variables de configuration",
                "Comparer avec le dernier déploiement fonctionnel",
            ],
        ),
        (
            (r"consumer lag|lag=|under-replicated|rebalance",),
            "medium",
            "Le flux Kafka présente un retard de consommation ou une instabilité de groupe.",
            ["Débit consommateur insuffisant", "Rebalances répétés ou partition lente"],
            [
                "Mesurer le lag par partition et son évolution",
                "Vérifier les rebalances et la santé des consommateurs",
                "Comparer le débit produit au débit consommé",
            ],
        ),
        (
            (r"timeout|connection refused|503|unavailable",),
            "high",
            "Une dépendance est lente ou indisponible.",
            ["Dépendance indisponible", "Saturation réseau ou applicative"],
            [
                "Identifier la dépendance et tester sa disponibilité",
                "Vérifier latence, taux d'erreur et saturation",
                "Contrôler les changements récents avant toute relance",
            ],
        ),
    )

    for patterns, severity, summary, causes, actions in rules:
        evidence = _matching_lines(logs, patterns)
        if evidence:
            return ModelAnalysis(
                severity=severity,
                summary=summary,
                probable_causes=causes,
                evidence=evidence,
                recommended_actions=actions,
                confidence=0.72,
            )

    non_empty = [line.strip()[:300] for line in logs.splitlines() if line.strip()]
    return ModelAnalysis(
        severity="low",
        summary="Aucun motif d'incident connu n'a été détecté par le moteur heuristique.",
        probable_causes=["Informations insuffisantes pour établir une cause"],
        evidence=non_empty[:2] or ["Aucune ligne exploitable"],
        recommended_actions=[
            "Élargir la fenêtre temporelle des logs",
            "Ajouter les événements et métriques associés",
            "Utiliser le moteur Ollama pour une analyse contextuelle",
        ],
        confidence=0.25,
    )


async def analyze_incident(
    request: AnalysisRequest,
    ollama: OllamaClient,
    default_model: str,
) -> AnalysisResponse:
    started = time.perf_counter()
    redaction = redact_sensitive_data(request.logs)
    model = request.model or default_model

    if request.engine == "heuristic":
        analysis = heuristic_analysis(redaction.text)
        selected_model = None
    else:
        analysis = await ollama.analyze(redaction.text, request.source, model)
        selected_model = model

    duration_ms = int((time.perf_counter() - started) * 1000)
    return AnalysisResponse(
        **analysis.model_dump(),
        engine=request.engine,
        model=selected_model,
        duration_ms=duration_ms,
        redactions=redaction.count,
    )
