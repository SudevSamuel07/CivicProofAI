from fastapi import APIRouter, HTTPException, Query
from . import replay


def router(db):
    api = APIRouter(prefix="/agentproof")

    @api.get("/runs")
    def recent(limit: int = Query(30, ge=1, le=100)):
        return db.recent(limit)

    @api.get("/runs/{key}/replay")
    def recorded(key: str, stage: int | None = Query(None, ge=0)):
        report = db.get(key)
        if not report or (stage is not None and stage >= len(report["events"])):
            raise HTTPException(404, "Unknown run or stage")
        return replay(report, stage)

    return api
