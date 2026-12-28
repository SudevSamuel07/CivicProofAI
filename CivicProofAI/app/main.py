from pathlib import Path
import json, os
from agentproof.judge import Model
from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, Response
from prometheus_client import generate_latest, CONTENT_TYPE_LATEST
from agentproof import Store
from agentproof.api import router
from .engine import Profile
from .workflow import run

app = FastAPI(title="CivicProof • Synthetic demo", version="0.2.0")
store = Store()
app.include_router(router(store))


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Invalid fields or value range."}, status_code=422)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/dashboard", include_in_schema=False)
def dashboard():
    return FileResponse(Path(__file__).with_name("dashboard.html"))


@app.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/experiment")
def experiment():
    path = Path(__file__).resolve().parents[1] / "docs" / "experiment.json"
    if not path.exists():
        raise HTTPException(404)
    data = json.loads(path.read_text())
    return {
        "summary": data["summary"],
        "examples": [
            {"fault": x["fault"], "steps": x["recovery"]["steps"]}
            for x in data["raw"]
            if not x["recovery"]["completed"]
        ][:5],
    }


@app.post("/v1/discover")
def screen(profile: Profile):
    judges = [
        Model(os.environ["JUDGE_URL_" + i], os.environ["JUDGE_MODEL_" + i])
        for i in ("1", "2")
        if os.getenv("JUDGE_MODEL_" + i)
    ]
    result, _ = run(profile, store, judges=judges)
    return JSONResponse(result, headers={"Cache-Control": "no-store"})
