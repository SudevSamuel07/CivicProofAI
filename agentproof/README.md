# AgentProof SDK

Standalone evaluation and recording library. Install with `python -m pip install ./agentproof` from the parent directory or install the wheel. No CivicProof import or data required.

```python
from time import perf_counter
from agentproof import Recorder, Store, replay

audit = Recorder("search/v1", {"search": "lookup"})
start = perf_counter()
audit.record("search", "lookup", start, ["public-id"], ["public-id"])
report = audit.finish("completed", Store())
print(replay(report))
```

Only supply sanitized, JSON-safe outputs and references. Inputs are redacted, but arbitrary outputs are not automatically scrubbed. Use public labels or aggregate counts. Callers supply reference facts, argument checks and model accounting. The SDK does not sandbox tools. Replay recomputes decisions against stored references, without calling providers. It cannot authenticate a modified database.

Run `agentproof` to list reports or `agentproof RUN_ID --stage 0` for one recorded decision. Mount `agentproof.api.router(Store())` in a private FastAPI instance. Default database agentproof.db, override DATABASE_URL for SQLAlchemy. Install the queue extra for jobs and postgres extra for PostgreSQL. The evaluator passed to jobs.build must be trusted, side-effect free and idempotent. Use a private Redis broker. Duplicate suppression applies to results within a 24-hour window. External effects are not exactly once. No public release or license selected.
