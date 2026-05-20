import asyncio

from langgraph.types import Command

from clinical_app.graph import graph


async def main() -> None:
    cfg = {"configurable": {"thread_id": "t1"}}
    r1 = await graph.ainvoke({"patient_raw": "Céphalées depuis 3 jours, photophobie"}, cfg)
    print("after first invoke:", list(r1.keys()) if isinstance(r1, dict) else r1)
    r2 = await graph.ainvoke(
        Command(resume={"validated": True, "comments": "Surveillance, pas d'urgence vitale"}),
        cfg,
    )
    print("final_report snippet:", (r2.get("final_report") or "")[:200])


if __name__ == "__main__":
    asyncio.run(main())
