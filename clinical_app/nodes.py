from __future__ import annotations

import json
from typing import Any

from langgraph.types import interrupt

from clinical_app.llm_utils import ainvoke_text
from clinical_app.state import ClinicalState


async def agent_collecteur(state: ClinicalState) -> dict[str, Any]:
    """Normalise les informations brutes du patient en structure JSON."""
    raw = state.get("patient_raw") or ""
    system = (
        "Tu es un assistant médical de collecte d'informations. "
        "Réponds uniquement avec un JSON valide contenant les clés : "
        "motif_principal, antecedents (liste), traitement_actuel, "
        "symptomes_detail, contexte_social."
    )
    text = await ainvoke_text(system, raw)
    try:
        start = text.find("{")
        end = text.rfind("}") + 1
        structured = json.loads(text[start:end]) if start >= 0 and end > start else {}
    except json.JSONDecodeError:
        structured = {"motif_principal": text[:500], "parse_error": True}
    return {"patient_structured": structured}


async def agent_synthese(state: ClinicalState) -> dict[str, Any]:
    """Produit une synthèse clinique préliminaire (non définitive)."""
    structured = state.get("patient_structured") or {}
    system = (
        "Tu es un médecin formateur. Rédige une synthèse clinique PRÉLIMINAIRE "
        "en 3 paragraphes : présentation, hypothèses différentielles courtes, "
        "éléments manquants à préciser. Ton factuel, sans diagnostic définitif."
    )
    user = json.dumps(structured, ensure_ascii=False, indent=2)
    text = await ainvoke_text(system, user)
    return {"preliminary_synthesis": text}


def noeud_validation_medecin(state: ClinicalState) -> dict[str, Any]:
    """
    Point d'arrêt pour validation humaine (médecin traitant).
    La valeur de reprise est un dict : validated (bool), comments (str), edits (str optionnel).
    """
    payload = {
        "preliminary_synthesis": state.get("preliminary_synthesis", ""),
        "patient_structured": state.get("patient_structured", {}),
        "hint": "Répondez avec un objet JSON : "
        '{"validated": true/false, "comments": "...", "edits": "texte optionnel"}',
    }
    feedback = interrupt(payload)
    if isinstance(feedback, str):
        try:
            start = feedback.find("{")
            end = feedback.rfind("}") + 1
            feedback = json.loads(feedback[start:end]) if start >= 0 else {"comments": feedback}
        except json.JSONDecodeError:
            feedback = {"validated": True, "comments": feedback}
    return {"physician_feedback": feedback}


async def agent_rapport_final(state: ClinicalState) -> dict[str, Any]:
    """Génère le rapport final structuré en intégrant l'avis du médecin."""
    structured = state.get("patient_structured") or {}
    prelim = state.get("preliminary_synthesis") or ""
    fb = state.get("physician_feedback") or {}
    system = (
        "Tu rédiges un RAPPORT D'ORIENTATION clinique structuré pour un dossier de formation. "
        "Sections obligatoires : 1) Identité synthétique du motif 2) Synthèse clinique 3) "
        "Intégration des remarques du médecin traitant 4) Pistes d'orientation / examens "
        "complémentaires 5) Avertissement : document pédagogique, non substitut à une "
        "consultation réelle."
    )
    user = json.dumps(
        {"donnees": structured, "synthese_preliminaire": prelim, "avis_medecin": fb},
        ensure_ascii=False,
        indent=2,
    )
    text = await ainvoke_text(system, user)
    return {"final_report": text}
