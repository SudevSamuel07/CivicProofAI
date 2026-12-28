"""Domain-independent gates for paired, labelled evaluation runs."""

from math import ceil


def summarize(rows, seconds):
    durations = sorted(r["ms"] for r in rows)
    n = len(rows)
    if not n or seconds <= 0:
        raise ValueError("Empty run or invalid duration")
    return {
        **{k: sum(r[k] for r in rows) for k in rows[0] if k != "ms"},
        **{f"p{p}_ms": durations[ceil(n * p / 100) - 1] for p in (50, 95, 99)},
        "count": n,
        "seconds": round(seconds, 3),
        "runs_per_s": round(n / seconds, 2),
    }


def regressions(before, after, *, minimum=(), maximum=(), tolerances=None):
    limits = tolerances or {}
    return [k for k in minimum if after[k] < before[k] - limits.get(k, 0)] + [
        k for k in maximum if after[k] > before[k] + limits.get(k, 0)
    ]
