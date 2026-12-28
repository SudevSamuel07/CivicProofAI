"""Development probes, intentionally exercising the configured vocabulary."""

import json, time
from pathlib import Path
from app.search import rank

queries = {
    "life": "PMJJBY",
    "survivor": "PMJJBY",
    "death": "PMJJBY",
    "accident": "PMSBY",
    "injury": "PMSBY",
    "accidental": "PMSBY",
    "pension": "SSY",
    "retirement": "SSY",
    "elderly": "SSY",
    "marriage": "KL",
    "bride": "KL",
    "wedding": "KL",
}


def compare():
    results = {}
    for mode in ["keyword", "vector", "hybrid"]:
        rows = []
        for q, key in queries.items():
            state = "Karnataka" if key == "SSY" else "Telangana"
            rank.cache_clear()
            before = time.perf_counter_ns()
            ids = rank(q, state, mode)
            rows.append(
                dict(
                    query=q,
                    state=state,
                    expected=key,
                    ids=ids,
                    us=(time.perf_counter_ns() - before) / 1000,
                )
            )
        results[mode] = dict(
            recall_at_1=sum(x["ids"][:1] == (x["expected"],) for x in rows) / len(rows),
            raw=rows,
        )
    return results


if __name__ == "__main__":
    result = compare()
    Path("docs/retrieval.json").write_text(json.dumps(result, indent=2))
    if result["hybrid"]["recall_at_1"] < 1:
        raise RuntimeError("Development vocabulary regression")
