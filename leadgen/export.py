"""Export des leads : CSV (ouvrable dans Excel ou Google Sheets), JSON et fiches d'appel en Markdown."""

from __future__ import annotations

import csv
import json
from datetime import datetime
from pathlib import Path

from .ia.scoring import LIBELLES_TRANCHES, type_effectif
from .modeles import Candidat
from .naf import secteur

# Les 13 premières colonnes suivent l'ordre des champs demandés ; les suivantes servent à l'appel.
COLONNES = [
    "prenom", "nom", "poste", "entreprise", "site_web", "secteur", "taille", "localisation",
    "email", "telephone", "linkedin", "signal_detecte", "source_signal", "url_signal", "date_signal",
    "temperature", "justification_temperature", "score", "confiance",
    "rang", "siren", "code_naf", "chiffre_affaires", "fonction_a_appeler", "fiabilite_coordonnees",
    "source_contact", "nb_signaux", "cas_usage", "accroche_appel", "questions_decouverte",
    "fiche_annuaire", "mode_scoring",
]

NOMS_SOURCES = {"france_travail": "France Travail (offre d'emploi)", "boamp": "BOAMP (appel d'offres public)",
                "actualites": "Presse"}


def _signal_principal(c: Candidat):
    return max(c.signaux, key=lambda s: (s.date.toordinal() if s.date else 0))


def ligne(rang: int, c: Candidat) -> dict:
    e, ev, ct, s = c.entreprise, c.evaluation, c.contact, _signal_principal(c)
    effectif = LIBELLES_TRANCHES.get(e.tranche_effectif or "")
    taille = " · ".join(x for x in [f"{effectif} salariés" if effectif else "effectif non diffusé", e.categorie or ""] if x)
    return {
        "prenom": ct.prenom if ct else "",
        "nom": ct.nom if ct else "",
        "poste": ct.fonction if ct else "",
        "entreprise": e.nom,
        "site_web": e.site_web or "",
        "secteur": secteur(e.naf) or (e.naf or ""),
        "taille": taille,
        "localisation": (ct.localisation if ct and ct.localisation else f"{e.ville} ({e.departement})" if e.ville else ""),
        "email": (ct.email if ct else "") or "",
        "telephone": (ct.telephone if ct else "") or "",
        "linkedin": (ct.linkedin if ct else "") or "",
        "signal_detecte": ev["signal_cle"],
        "source_signal": NOMS_SOURCES.get(s.source, s.source),
        "url_signal": s.url,
        "date_signal": s.date.isoformat() if s.date else "",
        "temperature": ev["temperature"],
        "justification_temperature": ev["justification"],
        "score": ev["score"],
        "confiance": ev["confiance"],
        "rang": rang,
        "siren": e.siren,
        "code_naf": e.naf,
        "chiffre_affaires": f"{e.chiffre_affaires:.0f}" if e.chiffre_affaires else "",
        "fonction_a_appeler": ev["decideur_cible"],
        "fiabilite_coordonnees": ct.note if ct else "",
        "source_contact": ct.source if ct else "",
        "nb_signaux": len(c.signaux),
        "cas_usage": ", ".join(ev["cas_usage"]),
        "accroche_appel": ev["accroche_appel"],
        "questions_decouverte": " | ".join(ev["questions_decouverte"]),
        "fiche_annuaire": e.lien_annuaire,
        "mode_scoring": ev.get("mode", ""),
    }


def fiche_markdown(rang: int, c: Candidat) -> str:
    d = ligne(rang, c)
    emoji = {"chaud": "🔥", "tiède": "🌤️", "froid": "❄️"}.get(d["temperature"], "")
    signaux = "\n".join(
        f"  - {x.date.isoformat() if x.date else '?'} · {x.source} · [{x.titre}]({x.url})"
        for x in sorted(c.signaux, key=lambda x: x.date.toordinal() if x.date else 0, reverse=True)
    )
    questions = "\n".join(f"  {i}. {q}" for i, q in enumerate(c.evaluation["questions_decouverte"], 1))
    contact = " · ".join(v for v in [d["email"], d["telephone"]] if v) or "à compléter (voir LinkedIn ou le standard)"
    fiabilite = f" ({d['fiabilite_coordonnees']})" if d["fiabilite_coordonnees"] else ""
    site = f" · [{d['site_web']}]({d['site_web']})" if d["site_web"] else ""
    return f"""## {rang}. {d['entreprise']} : {emoji} {d['temperature']} ({d['score']}/100, confiance {d['confiance']})

- **Entreprise** : {d['secteur']}, {d['taille']}, {d['localisation']}. SIREN {d['siren']}{site} · [Fiche officielle]({d['fiche_annuaire']})
- **Qui appeler** : {f"{d['prenom']} {d['nom']}".strip() or 'non identifié'} ({d['poste']}). Fonction visée : {d['fonction_a_appeler']}
- **Coordonnées** : {contact}{fiabilite}{f". [LinkedIn]({d['linkedin']})" if d['linkedin'] else ""}
- **Signal détecté** : {d['signal_detecte']} Source : {d['source_signal']}, [lien]({d['url_signal']})
- **Offre à proposer** : {d['cas_usage']}
- **Pourquoi cette température** : {d['justification_temperature']}
- **Accroche** : « {d['accroche_appel']} »
- **Questions de découverte** :
{questions}
- **Tous les signaux** :
{signaux}
"""


def exporter(leads: list[Candidat], dossier: Path, statistiques: dict) -> dict[str, Path]:
    dossier.mkdir(parents=True, exist_ok=True)
    horodatage = datetime.now().strftime("%Y-%m-%d_%Hh%M")
    chemins = {
        "csv": dossier / f"leads_{horodatage}.csv",
        "json": dossier / f"leads_{horodatage}.json",
        "md": dossier / f"leads_{horodatage}.md",
    }
    lignes = [ligne(i, c) for i, c in enumerate(leads, 1)]
    # Point-virgule et BOM UTF-8 : le CSV s'ouvre directement dans Excel en français.
    with open(chemins["csv"], "w", newline="", encoding="utf-8-sig") as f:
        ecrivain = csv.DictWriter(f, fieldnames=COLONNES, delimiter=";")
        ecrivain.writeheader()
        ecrivain.writerows(lignes)
    chemins["json"].write_text(
        json.dumps({"statistiques": statistiques, "leads": lignes}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    entete = (
        f"# Leads Katalyx : Agents IA et Audit IA ({datetime.now().strftime('%d/%m/%Y')})\n\n"
        + " · ".join(f"{k} : {v}" for k, v in statistiques.items())
        + "\n\n"
    )
    chemins["md"].write_text(entete + "\n".join(fiche_markdown(i, c) for i, c in enumerate(leads, 1)), encoding="utf-8")
    return chemins
