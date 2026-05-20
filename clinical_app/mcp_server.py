"""
Serveur MCP (stdio) : outils réutilisables par un agent ou un autre client MCP.

Lancement (après `pip install mcp`) :
  python -m clinical_app.mcp_server

Dans Cursor ou un autre hôte MCP, référencer ce script comme serveur stdio.
Les étudiants peuvent enrichir les outils (références, scores, bases locales fictives).
"""

from __future__ import annotations

import asyncio

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import TextContent, Tool

server = Server("orientation-clinique-mcp")


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="checklist_orientation",
            description=(
                "Retourne une checklist pédagogique des points à couvrir avant "
                "une orientation clinique (fictif, formation uniquement)."
            ),
            inputSchema={
                "type": "object",
                "properties": {
                    "specialite": {
                        "type": "string",
                        "description": "Ex. médecine générale, urgences",
                    }
                },
                "required": [],
            },
        ),
        Tool(
            name="rappel_legaux_formation",
            description="Rappels légaux et déontologiques pour un exercice de simulation.",
            inputSchema={"type": "object", "properties": {}, "required": []},
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    if name == "checklist_orientation":
        spec = (arguments or {}).get("specialite") or "général"
        text = (
            f"Checklist ({spec}) : anamnèse complète, signes d'alarme, "
            "contexte psycho-social, traitements en cours, allergies, "
            "fonction rénale si médicaments néphrotoxiques, grossesse si pertinent."
        )
        return [TextContent(type="text", text=text)]
    if name == "rappel_legaux_formation":
        return [
            TextContent(
                type="text",
                text=(
                    "Simulation uniquement. Pas de diagnostic réel ni de prescription. "
                    "Données patients fictives ou anonymisées RGPD."
                ),
            )
        ]
    return [TextContent(type="text", text=f"Outil inconnu: {name}")]


async def main() -> None:
    async with stdio_server() as (read, write):
        await server.run(read, write, server.create_initialization_options())


if __name__ == "__main__":
    asyncio.run(main())
