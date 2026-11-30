"""Mode relais : les requêtes à Claude passent par des fichiers au lieu de l'API.

Utile sans crédit API. Le pipeline écrit chaque requête (prompt système, message, schéma JSON attendu)
dans `data/relais/demandes/`. Claude y répond depuis une session Claude Code, avec exactement les mêmes
prompts, en déposant un JSON conforme au schéma dans `data/relais/reponses/`. À la relance suivante, le
pipeline lit ces réponses, les valide avec le même schéma Pydantic que l'API, puis continue.

Les signaux collectés sont mis en cache pour la journée : chaque relance rejoue exactement les mêmes
données, donc les mêmes requêtes, et les réponses déjà déposées restent valables.
"""

from __future__ import annotations

import hashlib
import json
import logging
from pathlib import Path
from typing import TypeVar

from pydantic import BaseModel, ValidationError

log = logging.getLogger(__name__)
T = TypeVar("T", bound=BaseModel)


class ClientRelais:
    def __init__(self, dossier: Path):
        self.demandes = dossier / "demandes"
        self.reponses = dossier / "reponses"
        self.demandes.mkdir(parents=True, exist_ok=True)
        self.reponses.mkdir(parents=True, exist_ok=True)
        self.jetons_entree = 0
        self.jetons_sortie = 0
        self.en_attente = 0
        self.utilisees = 0

    @staticmethod
    def identifiant(systeme: str, message: str, schema: type[BaseModel]) -> str:
        empreinte = hashlib.sha256(f"{schema.__name__}\n{systeme}\n{message}".encode()).hexdigest()[:16]
        return f"{schema.__name__.lower()}_{empreinte}"

    def structurer(self, systeme: str, message: str, schema: type[T], effort: str = "medium",
                   max_tokens: int = 16000) -> T | None:
        ident = self.identifiant(systeme, message, schema)
        reponse = self.reponses / f"{ident}.json"
        if reponse.exists():
            try:
                resultat = schema.model_validate_json(reponse.read_text(encoding="utf-8"))
            except ValidationError as erreur:
                log.error("Réponse relais invalide %s : %s", reponse.name, erreur)
                return None
            self.utilisees += 1
            return resultat

        # Le prompt système est commun à beaucoup de requêtes : on l'écrit une seule fois.
        nom_systeme = "systeme_" + hashlib.sha256(systeme.encode()).hexdigest()[:12] + ".md"
        chemin_systeme = self.demandes / nom_systeme
        if not chemin_systeme.exists():
            chemin_systeme.write_text(systeme, encoding="utf-8")
        demande = {
            "identifiant": ident,
            "schema": schema.__name__,
            "effort": effort,
            "systeme": nom_systeme,
            "message": message,
            "schema_json": schema.model_json_schema(),
        }
        (self.demandes / f"{ident}.json").write_text(json.dumps(demande, ensure_ascii=False, indent=2), encoding="utf-8")
        self.en_attente += 1
        return None
