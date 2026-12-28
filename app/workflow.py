import os, re, time, sqlite3
from datetime import date
from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from agentproof import Recorder, tracer
from .engine import Profile, CATALOG, discover, check
from .search import rank
from .languages import STATUS, render, NOTICE

POLICY = dict(
    profile="validate",
    document="sample_parser",
    discovery="rank",
    eligibility="rules",
    guidance="translate",
    verification="audit",
    repair="fallback",
)


class State(TypedDict, total=False):
    ids: list
    facts: dict
    rows: list
    failed: bool
    retries: int
    blocked: bool


SAMPLES = {"sample-18": "AGE: 18", "sample-52": "AGE: 52", "sample-70": "AGE: 70"}


def run(
    profile: Profile,
    store=None,
    *,
    fault="",
    today=None,
    recover=True,
    persist=True,
    budget=8,
    judges=(),
):
    today = today or date.today()
    rec = Recorder("civicproof/2", POLICY)
    lang = profile.language
    reference = {r["id"]: STATUS.index(r["result"]) for r in discover(profile, today)}
    expected = render(reference, lang)

    def execute(stage, s):
        begin = time.perf_counter()
        attempt = s.get("retries", 0)
        tool = POLICY[stage]
        err = None
        args = True
        patch = {}
        actual = target = True
        if begin - rec.start > budget:
            err = "deadline"
        elif stage == "profile":
            actual = Profile.model_validate(profile.model_dump()) == profile
        elif stage == "document" and profile.document:
            match = re.fullmatch(r"AGE: (\d+)", SAMPLES[profile.document])
            actual = bool(match and profile.age == int(match[1]))
            if not actual:
                patch["blocked"] = True
        elif stage == "discovery":
            target = sorted(reference)
            try:
                if fault in ("timeout", "database") and not attempt:
                    raise TimeoutError()
                if fault == "arguments" and not attempt:
                    args = False
                ids = (
                    list(reference)
                    if attempt
                    else list(
                        rank(
                            profile.topic,
                            profile.state,
                            "hybrid",
                            bool(os.getenv("SEARCH_DSN")),
                        )
                    )
                )
                if fault == "retrieval" and not attempt:
                    ids = []
                patch["ids"] = ids
                actual = sorted(ids)
            except (TimeoutError, ConnectionError):
                err = "unavailable"
            except Exception as exc:
                import psycopg

                if not isinstance(exc, psycopg.OperationalError):
                    raise
                err = "database"
        elif stage == "eligibility":
            actual = {
                r["id"]: STATUS.index(check(r, profile.age, today))
                for r in CATALOG
                if r["id"] in s["ids"]
            }
            target = reference
            patch["facts"] = actual
        elif stage == "guidance":
            if fault == "model" and not attempt:
                err = "unavailable"
            rows = render(s["facts"], lang)
            if rows and (
                fault == "persistent" or (fault == "unsupported" and not attempt)
            ):
                rows[0]["result"] = "guaranteed"
            patch["rows"] = rows
        elif stage == "verification":

            def public(rows):
                return [[r["id"], r["result"], r["url"], r["evidence"]] for r in rows]

            actual = public(s["rows"])
            target = public(expected)
            args = all(
                set(re.findall(r"\d+", r["evidence"]))
                == set(re.findall(r"\d+", src["evidence"]))
                for r in s["rows"]
                for src in CATALOG
                if src["id"] == r["id"]
            )
            if judges and args and actual == target and actual:
                from agentproof.judge import judge

                rating = judge(actual, judges)
                rec.report.update(rating)
                if rating["supported"] is not True:
                    err = "judge_review"
                    patch["blocked"] = True
        elif stage == "repair":
            patch.update(retries=1, failed=False)
        ok = rec.record(stage, tool, begin, actual, target, args, err)
        patch["failed"] = not ok
        return patch

    graph = StateGraph(State)
    sequence = list(POLICY)[:-1]

    def node(name):
        def invoke(state):
            with tracer.start_as_current_span(name) as span:
                span.set_attribute("run.id", rec.report["id"])
                return execute(name, state)

        return invoke

    for name in POLICY:
        graph.add_node(name, node(name))
    graph.add_edge(START, "profile")

    def route(next_stage):
        def choose(s):
            if not s["failed"]:
                return next_stage
            if (
                s.get("blocked")
                or s.get("retries")
                or not recover
                or time.perf_counter() - rec.start > budget
            ):
                return END
            return "repair"

        return choose

    for name, nxt in zip(sequence, sequence[1:] + [END]):
        graph.add_conditional_edges(name, route(nxt))
    graph.add_edge("repair", "discovery")
    db = (
        sqlite3.connect(
            os.getenv("CHECKPOINT_DB", "checkpoints.db"),
            check_same_thread=False,
            timeout=15,
        )
        if persist
        else None
    )
    try:
        with tracer.start_as_current_span("civicproof") as span:
            rec.report["trace_id"] = format(span.get_span_context().trace_id, "032x")
            workflow = graph.compile(checkpointer=SqliteSaver(db) if db else None)
            end = workflow.invoke(
                {"retries": 0},
                {
                    "configurable": {"thread_id": rec.report["id"]},
                    "recursion_limit": 15,
                },
            )
    finally:
        if db:
            db.close()
    ok = (
        not end["failed"]
        and "rows" in end
        and time.perf_counter() - rec.start <= budget
    )
    report = rec.finish("completed" if ok else "review", store)
    return {
        "as_of": today.isoformat(),
        "notice": NOTICE[lang] if ok else "Human review required. No result released.",
        "results": end["rows"] if ok else [],
        "execution_id": report["id"],
        "status": report["status"],
    }, report
