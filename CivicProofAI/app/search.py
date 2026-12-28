"""Small controlled vocabulary embeddings plus lexical ranking."""

from functools import lru_cache
import math, os
from .engine import CATALOG

VOCAB = [
    {"life", "death", "survivor"},
    {"accident", "injury", "accidental"},
    {"pension", "senior", "elderly", "retirement"},
    {"marriage", "wedding", "bride"},
    {"insurance", "cover", "policy"},
]


def embed(text):
    words = set(text.lower().split())
    values = [int(bool(words & group)) for group in VOCAB]
    length = math.sqrt(sum(values)) or 1
    return [v / length for v in values]


def connection():
    import psycopg

    return psycopg.connect(os.environ["SEARCH_DSN"], connect_timeout=3)


def seed():
    with connection() as c:
        c.execute("CREATE EXTENSION IF NOT EXISTS vector")
        c.execute(
            "CREATE TABLE IF NOT EXISTS scheme_index(id text primary key, body text, embedding vector(5))"
        )
        for row in CATALOG:
            c.execute(
                "INSERT INTO scheme_index VALUES (%s,%s,%s::vector) ON CONFLICT(id) DO UPDATE SET body=excluded.body,embedding=excluded.embedding",
                (row["id"], row["topic"], str(embed(row["topic"]))),
            )


@lru_cache(128)
def rank(query, state, mode="hybrid", postgres=False):
    records = {r["id"]: r["topic"] for r in CATALOG if r["state"] in ("Central", state)}
    q = embed(query)
    if postgres:
        with connection() as c:
            scores = c.execute(
                """SELECT id,ts_rank(to_tsvector('simple',body),plainto_tsquery('simple',%s)),
                -(embedding <#> %s::vector) FROM scheme_index WHERE id=ANY(%s) ORDER BY id""",
                (query, str(q), list(records)),
            ).fetchall()
    else:
        scores = [
            (
                key,
                len(set(query.split()) & set(body.split())),
                sum(a * b for a, b in zip(q, embed(body))),
            )
            for key, body in records.items()
        ]
    if query == "all":
        return tuple(records)
    fused = {}
    for col in {"keyword": [1], "vector": [2], "hybrid": [1, 2]}[mode]:
        for i, row in enumerate(sorted(scores, key=lambda r: (-r[col], r[0]))):
            if row[col] > 0:
                fused[row[0]] = fused.get(row[0], 0) + 1 / (61 + i)
    return tuple(sorted(fused, key=lambda k: (-fused[k], k)))
