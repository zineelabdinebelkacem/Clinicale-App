from __future__ import annotations

from typing import Any, Optional

from typing_extensions import TypedDict


class ClinicalState(TypedDict, total=False):
    """État partagé entre les nœuds du graphe."""

    patient_raw: str
    patient_structured: dict[str, Any]
    preliminary_synthesis: str
    physician_feedback: Optional[dict[str, Any]]
    final_report: str


def empty_state() -> ClinicalState:
    return {
        "patient_raw": "",
        "patient_structured": {},
        "preliminary_synthesis": "",
        "physician_feedback": None,
        "final_report": "",
    }
