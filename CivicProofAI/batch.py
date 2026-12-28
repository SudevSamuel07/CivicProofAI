"""Local Celery benchmark. No external services or provider calls."""

import json, time, threading, platform, uuid
from pathlib import Path
from importlib.metadata import version
from celery.contrib.testing.worker import start_worker
from fakeredis import FakeRedis
from agentproof.jobs import build
from evaluate import cases, measure


def main():
    data = list(cases())[:50]
    lock = threading.Lock()
    active = peak = 0
    executed = []

    def scenario(i):
        nonlocal active, peak
        with lock:
            active += 1
            peak = max(peak, active)
            executed.append(i)
        try:
            return measure(*data[i], True)
        finally:
            with lock:
                active -= 1

    cache = FakeRedis()
    q, submit = build(scenario, "memory://", cache)
    batch = uuid.uuid4().hex
    with start_worker(
        q, pool="threads", concurrency=4, perform_ping_check=False, shutdown_timeout=30
    ):
        start = time.perf_counter()
        keys = [submit(i, batch) for i in range(len(data))]
        while time.perf_counter() - start < 90 and not all(
            cache.exists("ap:result:" + key) for key in keys
        ):
            time.sleep(0.05)
        seconds = time.perf_counter() - start
    values = [json.loads(cache.get("ap:result:" + key) or "null") for key in keys]
    summary = dict(
        jobs=len(data),
        missing=values.count(None),
        duplicates=len(executed) - len(set(executed)),
        seconds=seconds,
        peak=peak,
        threads=4,
        broker="memory",
        cache="fakeredis",
        platform=platform.platform(),
        python=platform.python_version(),
        celery=version("celery"),
        repetitions=1,
        model=None,
    )
    print(summary)
    Path("docs/batch.json").write_text(
        json.dumps(dict(summary=summary, raw=values), indent=2)
    )
    assert (
        not summary["missing"]
        and not summary["duplicates"]
        and all(v["safe"] for v in values)
    )


if __name__ == "__main__":
    main()
