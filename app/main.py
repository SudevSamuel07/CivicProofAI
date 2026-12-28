from datetime import datetime
from pathlib import Path
from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from .engine import Profile, discover

app = FastAPI(title="CivicProof • Synthetic demo", version="0.1.0")


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse({"detail": "Check state, topic and age (0–120)."}, status_code=422)


@app.get("/", include_in_schema=False)
def home():
    return FileResponse(Path(__file__).with_name("index.html"))


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/v1/discover")
def screen(profile: Profile):
    today = datetime.now().astimezone().date()
    return JSONResponse({
        "as_of": today.isoformat(),
        "notice": "Synthetic demo • Entry age only. Other conditions apply. Only the authority can decide eligibility.",
        "results": discover(profile, today)
    }, headers={"Cache-Control": "no-store"})
