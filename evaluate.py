"""Paired offline experiment with independently specified expected IDs and age bands."""

import itertools, json, time, platform, math, os
from datetime import date
from pathlib import Path
from importlib.metadata import version
import psutil
from app.workflow import run, Profile
from app.search import rank
from agentproof import replay

DAY = date(2026, 12, 29)
FAULTS = [
    "",
    "timeout",
    "model",
    "unsupported",
    "arguments",
    "database",
    "retrieval",
    "persistent",
]


def cases():
    for i, (state, lang, age, topic) in enumerate(
        itertools.product(
            ["Telangana", "Karnataka"],
            ["en", "hi", "te"],
            [None, *range(0, 84)],
            ["all", "insurance"],
        )
    ):
        yield Profile(state=state, language=lang, age=age, topic=topic), FAULTS[i % 8]


def oracle(p):
    def band(high):
        return 2 if p.age is None else int(not 18 <= p.age <= high)

    values = {"PMJJBY": band(50), "PMSBY": band(70)}
    if p.topic == "all":
        values.update({"KL": 3} if p.state == "Telangana" else {"SSY": 4})
    return values


def measure(p, fault, recover):
    start = time.perf_counter()
    response, r = run(p, today=DAY, fault=fault, recover=recover, persist=False)
    elapsed = (time.perf_counter() - start) * 1000
    expected = oracle(p)
    rows = response["results"]
    complete = response["status"] == "completed"
    correct = {x["id"]: x["code"] for x in rows} == expected
    citations = bool(rows) and all(
        x["url"].startswith("https://") and ".gov.in/" in x["url"] for x in rows
    )
    checks = replay(r)
    return dict(
        ms=round(elapsed, 3),
        completed=complete,
        correct=correct,
        citations=citations,
        safe=not rows or (correct and citations and checks["decisions"][-1]["passed"]),
        replay=checks["consistent"],
        retrieval=any(e["stage"] == "discovery" and e["passed"] for e in r["events"]),
        tools=all(e["tool"] == e["allowed"] for e in r["events"]),
        arguments=all(e["valid_args"] for e in r["events"]),
        steps=len(r["events"]),
        tokens=r["tokens"],
        cost=r["cost_usd"],
    )


from agentproof.quality import summarize, regressions


def experiment():
    process = psutil.Process()
    process.cpu_percent()
    data = [{"profile": p.model_dump(), "fault": fault} for p, fault in cases()]
    summary = {}
    for name in ("baseline", "recovery"):
        rank.cache_clear()
        start = time.perf_counter()
        for i, (p, fault) in enumerate(cases()):
            data[i][name] = measure(p, fault, name == "recovery")
        info = rank.cache_info()
        summary[name] = summarize([x[name] for x in data], time.perf_counter() - start)
        summary[name].update(
            cache_hits=info.hits,
            cache_misses=info.misses,
            cpu_percent=process.cpu_percent(),
            rss_bytes=process.memory_info().rss,
        )
    report = dict(
        summary=summary,
        day=str(DAY),
        platform=platform.platform(),
        python=platform.python_version(),
        versions={k: version(k) for k in ["langgraph", "fastapi", "sqlalchemy"]},
        model="deterministic templates",
        concurrency=1,
        repetitions=1,
        raw=data,
    )
    Path("docs/experiment.json").write_text(json.dumps(report), encoding="utf8")
    print(summary)
    return data


def gate(rows):
    for x in rows:
        r = x["recovery"]
        if regressions(
            x["baseline"], r, minimum=["correct", "safe"], maximum=["tokens"]
        ) or not (
            r["safe"]
            and r["replay"]
            and r["steps"] <= 11
            and r["completed"] == (x["fault"] != "persistent")
            and r["correct"] == r["completed"]
            and r["tokens"] <= x["baseline"]["tokens"]
        ):
            raise RuntimeError(str(x))


if __name__ == "__main__":
    gate(experiment())
