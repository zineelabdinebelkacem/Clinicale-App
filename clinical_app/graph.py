from __future__ import annotations

from langgraph.checkpoint.memory import MemorySaver
from langgraph.graph import END, START, StateGraph

from clinical_app.nodes import (
    agent_collecteur,
    agent_rapport_final,
    agent_synthese,
    noeud_validation_medecin,
)
from clinical_app.state import ClinicalState


def build_graph():
    g = StateGraph(ClinicalState)
    g.add_node("collecte", agent_collecteur)
    g.add_node("synthese_preliminaire", agent_synthese)
    g.add_node("validation_medecin", noeud_validation_medecin)
    g.add_node("rapport_final", agent_rapport_final)

    g.add_edge(START, "collecte")
    g.add_edge("collecte", "synthese_preliminaire")
    g.add_edge("synthese_preliminaire", "validation_medecin")
    g.add_edge("validation_medecin", "rapport_final")
    g.add_edge("rapport_final", END)

    return g.compile(checkpointer=MemorySaver())


graph = build_graph()
