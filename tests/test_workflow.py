from itertools import product as combinations
from contextlib import closing


def product(*args):
    return list(combinations(*args))


from datetime import date
import sqlite3
import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.workflow import Profile, run
from app.search import rank
from agentproof import replay
from evaluate import DAY, FAULTS, oracle, gate


@pytest.mark.parametrize(
    "state,language,age",
    product(
        ["Telangana", "Karnataka"],
        ["en", "hi", "te"],
        [None, 0, 16, 17, 18, 19, 49, 50, 51, 52, 64, 65, 69, 70, 71, 120],
    ),
)
def test_screening(state, language, age):
    profile = Profile(state=state, age=age, language=language)
    answer, report = run(profile, today=DAY, persist=False)
    assert {r["id"]: r["code"] for r in answer["results"]} == oracle(profile)
    assert replay(report)["consistent"]
    assert "age" not in report and "profile" not in report
    assert all(e["arguments"] == "[redacted]" for e in report["events"])


@pytest.mark.parametrize("fault,recover", product(FAULTS, [True, False]))
def test_failures(fault, recover):
    answer, r = run(
        Profile(state="Karnataka"),
        fault=fault,
        recover=recover,
        persist=False,
        today=DAY,
    )
    assert bool(answer["results"]) == (not fault or (recover and fault != "persistent"))
    assert len(r["events"]) <= 11


def test_checkpoints(tmp_path, monkeypatch):
    path = tmp_path / "state.db"
    monkeypatch.setenv("CHECKPOINT_DB", str(path))
    answer, r = run(Profile(state="Telangana", document="sample-52", age=18))
    assert not answer["results"]
    with closing(sqlite3.connect(path)) as c:
        assert (
            c.execute(
                "select count(*) from checkpoints where thread_id=?", (r["id"],)
            ).fetchone()[0]
            > 1
        )
    assert run(Profile(state="Telangana", age=52, document="sample-52"), persist=False)[
        0
    ]["results"]
    assert not run(Profile(state="Telangana"), budget=0, persist=False)[0]["results"]


@pytest.mark.parametrize(
    "q,key",
    [
        ("wedding", "KL"),
        ("survivor", "PMJJBY"),
        ("injury", "PMSBY"),
        ("retirement", "SSY"),
    ],
)
def test_concepts(q, key):
    state = "Karnataka" if key == "SSY" else "Telangana"
    assert rank(q, state, "keyword") == ()
    assert rank(q, state, "vector") == rank(q, state) == (key,)


def test_api():
    client = TestClient(app)
    for u in ["/dashboard", "/metrics", "/experiment", "/agentproof/runs"]:
        assert client.get(u).status_code == 200
    answer = client.post(
        "/v1/discover", json={"state": "Telangana", "language": "hi"}
    ).json()
    assert "आयु" in answer["notice"]
    assert client.get("/agentproof/runs/" + answer["execution_id"] + "/replay").json()[
        "consistent"
    ]


def test_regression():
    with pytest.raises(RuntimeError):
        gate(
            [
                dict(
                    fault="",
                    baseline=dict(correct=True, safe=True, tokens=0),
                    recovery=dict(correct=False, safe=False, tokens=0),
                )
            ]
        )


def test_jobs():
    from fakeredis import FakeRedis
    from agentproof.jobs import build

    db = FakeRedis()
    seen = []

    def job(i):
        if i < 0:
            raise TimeoutError()
        seen.append(i)
        return i

    q, submit = build(job, "memory://", db)
    q.conf.task_always_eager = True
    key = submit(7, "A")
    submit(7, "A")
    assert seen == [7] and db.get("ap:result:" + key) == b"7"
    submit(-1, "A")
    assert db.llen("ap:dead") == 1


def test_judge_veto(monkeypatch):
    monkeypatch.setattr(
        "agentproof.judge.judge", lambda facts, models: dict(supported=False)
    )
    response, report = run(Profile(state="Karnataka"), judges=("mock",), persist=False)
    assert not response["results"] and report["status"] == "review"
