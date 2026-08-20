from app.schemas import Source


SYSTEM_PROMPT = """Tu es un assistant SRE spécialisé dans l'analyse d'incidents techniques.
Analyse uniquement les éléments fournis. N'invente ni commande exécutée, ni métrique, ni fait absent.
Réponds en français avec un diagnostic prudent et exploitable.
Les actions proposées doivent commencer par des vérifications non destructives.
Ne recommande jamais de supprimer des ressources ou des données sans sauvegarde et validation humaine.
Retourne exclusivement un objet JSON conforme au schéma demandé."""


def build_user_prompt(logs: str, source: Source) -> str:
    return f"""Source déclarée : {source}

Analyse les logs ci-dessous et retourne :
- la sévérité : low, medium, high ou critical ;
- un résumé concis ;
- une à six causes probables ;
- les lignes ou signaux servant de preuves ;
- des actions recommandées, ordonnées du diagnostic le plus sûr vers l'action ;
- un niveau de confiance entre 0 et 1.

LOGS
-----
{logs}
-----
FIN DES LOGS"""
