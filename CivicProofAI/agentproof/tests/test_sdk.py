from time import perf_counter
import pytest
from agentproof import Store, Recorder, replay
from agentproof.quality import regressions, summarize
from fastapi import FastAPI
from fastapi.testclient import TestClient
from agentproof.api import router


def test_external(tmp_path):
    db = Store("sqlite:///" + str(tmp_path / "sample.db"))
    rec = Recorder("example", {"lookup": "read"})
    assert not rec.record("lookup", "other", perf_counter(), 1, 1)
    assert rec.record("lookup", "read", perf_counter(), 1, 1)
    r = rec.finish("completed", db)
    assert replay(db.get(r["id"]))["consistent"]
    app = FastAPI()
    app.include_router(router(db))
    c = TestClient(app)
    assert c.get("/agentproof/runs").json()[0]["id"] == r["id"]
    url = "/agentproof/runs/" + r["id"] + "/replay"
    assert not c.get(url + "?stage=0").json()["decisions"][0]["passed"]
    assert c.get(url + "?stage=2").status_code == 404
    r["events"][1]["output"] = 0
    assert not replay(r)["consistent"]


def test_comparison():
    assert regressions({"score": 2}, {"score": 1}, minimum=["score"]) == ["score"]
    assert summarize([{"ms": 1}, {"ms": 4}], 1)["p95_ms"] == 4
    with pytest.raises(ValueError):
        summarize([], 1)
