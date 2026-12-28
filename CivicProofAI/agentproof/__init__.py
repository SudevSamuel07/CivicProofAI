"""AgentProof recording SDK. Callers supply public, structured facts only."""

import os, time, uuid, json
from datetime import datetime, timezone
from sqlalchemy import create_engine, Column, String, JSON, Table, MetaData, select
from prometheus_client import Counter, Histogram
from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider

provider = TracerProvider()
if os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT"):
    from opentelemetry.sdk.trace.export import BatchSpanProcessor
    from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

    provider.add_span_processor(BatchSpanProcessor(OTLPSpanExporter()))
tracer = provider.get_tracer("agentproof")
calls = Counter("agentproof_calls", "Tool calls", ["stage", "status"])
latency = Histogram("agentproof_duration_seconds", "Execution time")
metadata = MetaData()
runs = Table(
    "ap_runs",
    metadata,
    Column("id", String, primary_key=True),
    Column("started", String, index=True),
    Column("report", JSON, nullable=False),
)


class Store:
    def __init__(self, url=None):
        self.engine = create_engine(
            url or os.getenv("DATABASE_URL", "sqlite:///agentproof.db"),
            pool_pre_ping=True,
        )
        metadata.create_all(self.engine)

    def save(self, report):
        with self.engine.begin() as c:
            c.execute(
                runs.insert().values(
                    id=report["id"], started=report["started"], report=report
                )
            )

    def recent(self, limit=50):
        with self.engine.connect() as c:
            return list(
                c.scalars(
                    select(runs.c.report).order_by(runs.c.started.desc()).limit(limit)
                )
            )

    def get(self, key):
        with self.engine.connect() as c:
            return c.scalar(select(runs.c.report).where(runs.c.id == key))


def now():
    return datetime.now(timezone.utc).isoformat()


def replay(report, index=None):
    """Re-evaluate sanitized recorded evidence without executing external tools."""
    events = report["events"]
    if index is not None:
        events = [events[index]]
    decisions = []
    for e in events:
        checks = {
            "tool": e["tool"] == e["allowed"],
            "arguments": e["valid_args"],
            "execution": e["error"] is None,
            "grounding": e["output"] == e["reference"],
        }
        decisions.append(
            {"stage": e["stage"], "checks": checks, "passed": all(checks.values())}
        )
    return {
        "mode": "recorded",
        "decisions": decisions,
        "consistent": all(
            d["passed"] == e["passed"] for d, e in zip(decisions, events)
        ),
    }


class Recorder:
    def __init__(self, workflow, policy):
        self.policy = policy
        self.start = time.perf_counter()
        self.report = {
            "id": uuid.uuid4().hex,
            "workflow": workflow,
            "started": now(),
            "events": [],
            "model": "rules",
            "prompt": "none",
            "tokens": 0,
            "cost_usd": 0,
        }

    def record(
        self, stage, tool, begin, output, reference, valid_args=True, error=None
    ):
        allowed = self.policy[stage]
        ok = allowed == tool and valid_args and error is None and output == reference
        event = dict(
            stage=stage,
            tool=tool,
            allowed=allowed,
            valid_args=valid_args,
            arguments="[redacted]",
            output=output,
            reference=reference,
            error=error,
            offset_ms=round((begin - self.start) * 1000, 3),
            ms=round((time.perf_counter() - begin) * 1000, 3),
            passed=ok,
        )
        self.report["events"].append(event)
        calls.labels(stage, "ok" if ok else "failed").inc()
        return ok

    def finish(self, status, store=None):
        elapsed = time.perf_counter() - self.start
        latency.observe(elapsed)
        self.report.update(status=status, ended=now(), ms=round(elapsed * 1000, 3))
        if store is not None:
            store.save(self.report)
        return self.report


def cli():
    import argparse

    p = argparse.ArgumentParser()
    p.add_argument("run", nargs="?")
    p.add_argument("--stage", type=int)
    a = p.parse_args()
    db = Store()
    print(
        json.dumps(replay(db.get(a.run), a.stage) if a.run else db.recent(10), indent=2)
    )
