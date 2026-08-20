# Incident AI Lab

Laboratoire local pour analyser des incidents techniques à partir de logs synthétiques, avec **Ollama**, **FastAPI** et une interface web légère.

Le projet transforme un bloc de logs en diagnostic structuré : sévérité, résumé, causes probables, éléments de preuve et actions recommandées. Il est conçu pour fonctionner localement et pour illustrer une approche DevOps/SRE prudente de l’IA générative.

> Ce dépôt contient uniquement des scénarios fictifs. N’envoyez jamais de logs de production non nettoyés dans un projet public.

## Fonctionnalités

- Analyse locale avec un modèle Ollama, `qwen3:8b` par défaut.
- Moteur heuristique utilisable sans modèle pour tester l’interface.
- Réponse JSON validée avec Pydantic.
- Masquage automatique des e-mails, adresses IP et secrets courants.
- Trois incidents synthétiques : Kubernetes, Kafka et erreur applicative.
- Interface web responsive sans framework JavaScript.
- API documentée automatiquement avec OpenAPI.
- Tests unitaires et configuration Docker.

## Architecture

```mermaid
flowchart LR
    U[Interface web] --> A[API FastAPI]
    A --> R[Redaction]
    R --> H[Moteur heuristique]
    R --> O[Ollama local]
    H --> J[Diagnostic JSON]
    O --> J
```

## Démarrage rapide

### Prérequis

- Python 3.11 ou plus récent
- Ollama actif sur `http://localhost:11434`
- Le modèle `qwen3:8b`, ou un autre modèle compatible

```bash
ollama pull qwen3:8b
```

### Installation locale

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e '.[dev]'
cp .env.example .env
uvicorn app.main:app --reload
```

Ouvrir [http://localhost:8000](http://localhost:8000). La documentation API est disponible sur [http://localhost:8000/docs](http://localhost:8000/docs).

### Docker

Ollama reste installé nativement sur le Mac pour bénéficier de Metal. Seule l’application est conteneurisée.

```bash
cp .env.example .env
docker compose up --build
```

## Utilisation de l’API

```bash
curl http://localhost:8000/api/analyze \
  -H 'Content-Type: application/json' \
  -d '{
    "source": "kubernetes",
    "engine": "ollama",
    "logs": "2026-08-20T10:00:00Z pod/api-7d9 Back-off restarting failed container"
  }'
```

Exemple de résultat :

```json
{
  "severity": "high",
  "summary": "Le conteneur redémarre en boucle.",
  "probable_causes": ["Échec du processus au démarrage"],
  "evidence": ["Back-off restarting failed container"],
  "recommended_actions": ["Consulter les logs du précédent conteneur"],
  "confidence": 0.82,
  "engine": "ollama",
  "model": "qwen3:8b",
  "duration_ms": 1240,
  "redactions": 0
}
```

## Principes de sécurité

- L’API Ollama n’est jamais exposée par ce projet.
- Les entrées sont limitées en taille.
- Les secrets évidents sont masqués avant l’analyse.
- Les recommandations sont informatives : aucune action n’est exécutée.
- Le projet ne possède aucun accès Kubernetes, Kafka ou infrastructure.

Voir [SECURITY.md](SECURITY.md) pour les limites importantes.

## Tests

```bash
pytest
```

Les tests n’ont pas besoin d’Ollama : ils utilisent le moteur heuristique et des composants isolés.

## Structure

```text
.
├── app/
│   ├── main.py
│   ├── analyzer.py
│   ├── ollama_client.py
│   ├── prompts.py
│   ├── redaction.py
│   ├── schemas.py
│   └── static/
├── docs/architecture.md
├── samples/
├── tests/
├── .github/workflows/ci.yml
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## Évolutions possibles

- Ajouter métriques Prometheus et traces OpenTelemetry.
- Comparer plusieurs modèles sur un jeu d’incidents versionné.
- Ajouter une base documentaire RAG avec des runbooks fictifs.
- Exporter un rapport d’incident en Markdown.
- Ajouter un agent en lecture seule sur une infrastructure simulée.

## Références

- [Ollama API](https://docs.ollama.com/api/introduction)
- [FastAPI](https://fastapi.tiangolo.com/)
- [OpenTelemetry GenAI](https://opentelemetry.io/docs/specs/semconv/gen-ai/)

## Licence

MIT — voir [LICENSE](LICENSE).
