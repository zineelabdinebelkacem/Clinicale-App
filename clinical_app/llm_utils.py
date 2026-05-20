from __future__ import annotations

import os
from typing import Optional

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_openai import ChatOpenAI


def get_chat_model() -> Optional[ChatOpenAI]:
    key = os.environ.get("OPENAI_API_KEY", "").strip()
    if not key:
        return None
    return ChatOpenAI(model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"), temperature=0.2)


async def ainvoke_text(system: str, user: str) -> str:
    model = get_chat_model()
    if model is None:
        return _fallback_text(system, user)
    resp = await model.ainvoke(
        [SystemMessage(content=system), HumanMessage(content=user)]
    )
    return str(resp.content)


def _fallback_text(system: str, user: str) -> str:
    """Mode démo sans clé API : sorties déterministes pour tests locaux."""
    s = system.lower()
    if "assistant médical de collecte" in s or "collecte d'informations" in s:
        return (
            '{"motif_principal": "Non précisé (mode démo)", '
            '"antecedents": [], "traitement_actuel": "", "frequence_symptomes": ""}'
        )
    if "synthèse préliminaire" in s or "synthese preliminaire" in s:
        return (
            "[Mode sans OPENAI_API_KEY] Synthèse préliminaire factice. "
            "Le patient décrit : " + user[:400]
        )
    if "rapport d'orientation" in s:
        return (
            "[Mode sans OPENAI_API_KEY]\n## Rapport d'orientation (démo)\n"
            "## Synthèse\n" + user[:1200]
        )
    return "[Mode sans OPENAI_API_KEY]\n" + user[:800]
