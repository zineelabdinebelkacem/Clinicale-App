from __future__ import annotations

import uuid
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from langgraph.types import Command
from pydantic import BaseModel, Field

from clinical_app.graph import graph

load_dotenv()

app = FastAPI(title="API orientation clinique (démo)", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class DemarrerWorkflow(BaseModel):
    patient_raw: str = Field(..., description="Texte libre décrivant le motif et le contexte patient")


class RepriseMedecin(BaseModel):
    validated: bool = True
    comments: str = ""
    edits: str | None = None


@app.post("/workflows")
def creer_workflow() -> dict[str, str]:
    return {"thread_id": str(uuid.uuid4())}


@app.post("/workflows/{thread_id}/run")
async def lancer_collecte_et_synthese(thread_id: str, body: DemarrerWorkflow) -> dict[str, Any]:
    """Exécute collecte + synthèse puis s'arrête sur la validation médecin (interrupt)."""
    cfg = {"configurable": {"thread_id": thread_id}}
    state = await graph.ainvoke({"patient_raw": body.patient_raw}, cfg)
    interrupts = state.get("__interrupt__")
    return {
        "thread_id": thread_id,
        "state": {k: v for k, v in state.items() if not k.startswith("__")},
        "pending_physician_review": bool(interrupts),
        "interrupts": interrupts,
    }


@app.post("/workflows/{thread_id}/resume")
async def reprise_apres_medecin(thread_id: str, body: RepriseMedecin) -> dict[str, Any]:
    """Reprend le graphe après décision / commentaires du médecin traitant."""
    cfg = {"configurable": {"thread_id": thread_id}}
    payload = body.model_dump(exclude_none=True)
    state = await graph.ainvoke(Command(resume=payload), cfg)
    interrupts = state.get("__interrupt__")
    return {
        "thread_id": thread_id,
        "state": {k: v for k, v in state.items() if not k.startswith("__")},
        "pending_physician_review": bool(interrupts),
        "interrupts": interrupts,
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


static_dir = Path(__file__).resolve().parent.parent / "static"
if static_dir.is_dir():
    app.mount("/ui", StaticFiles(directory=str(static_dir), html=True), name="ui")


@app.get("/")
def racine():
    index = static_dir / "index.html"
    if index.is_file():
        return FileResponse(index)
    return {"message": "API prête. Ouvrez /docs ou static/index.html via /ui/"}
