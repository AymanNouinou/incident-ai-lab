# Politique de sécurité

## Données autorisées

Utiliser uniquement des logs synthétiques, publics ou explicitement déclassifiés. Avant toute analyse, retirer les identifiants personnels, secrets, noms internes, URLs privées et données métier.

Le masquage automatique fourni est une protection supplémentaire, pas une garantie d’anonymisation.

## Exposition réseau

L’application et Ollama doivent rester accessibles uniquement depuis la machine locale. La configuration Docker publie l’interface sur `127.0.0.1:8000`.

Ne publiez jamais le port Ollama `11434` sur Internet.

## Actions recommandées

Les diagnostics sont des hypothèses. Toute action doit être relue et validée par un opérateur. Commencer par des commandes en lecture seule et prévoir une procédure de retour arrière.

## Signalement

Pour un dépôt dérivé, documenter un canal privé de signalement avant toute utilisation partagée.
