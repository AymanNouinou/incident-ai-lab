# Architecture et décisions

## Flux d’analyse

1. Le navigateur envoie les logs, la source et le moteur choisi.
2. L’API valide la taille et le format de la requête.
3. Le module de redaction masque les données sensibles courantes.
4. Le moteur heuristique ou Ollama produit le diagnostic.
5. Pydantic valide la structure du résultat.
6. L’interface affiche les causes, preuves et actions sans exécuter de commande.

## Pourquoi deux moteurs ?

Le moteur heuristique rend la démonstration reproductible sans modèle et permet des tests rapides. Ollama apporte une analyse contextuelle plus riche. L’interface indique toujours quel moteur a produit le résultat.

## Frontières de sécurité

Le projet est volontairement sans outil d’action :

- aucune connexion à Kubernetes ou Kafka ;
- aucun shell ;
- aucun accès à Jira, GitHub ou une plateforme d’observabilité ;
- aucun stockage des logs côté application ;
- aucune exposition publique des ports Docker.

Cette séparation permet d’évaluer la qualité des diagnostics avant d’envisager un agent en lecture seule.

## Limites

- Le masquage repose sur des expressions régulières et ne remplace pas une classification de données.
- Un LLM peut produire une analyse erronée malgré la validation JSON.
- Le score de confiance est fourni par le moteur et ne constitue pas une probabilité calibrée.
- Les exemples sont synthétiques et ne couvrent pas toutes les formes d’incident.
