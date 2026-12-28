from datetime import date, timedelta
from urllib.parse import urlparse

import pytest
from fastapi.testclient import TestClient

from app.engine import CATALOG, Profile, check, discover
from app.main import app

client = TestClient(app)
day = date(2026, 12, 29)


@pytest.mark.parametrize(
    "idx,age,inside",
    [
        (0, 17, False),
        (0, 18, True),
        (0, 50, True),
        (0, 51, False),
        (1, 17, False),
        (1, 18, True),
        (1, 70, True),
        (1, 71, False),
    ],
)
def test_bounds(idx, age, inside):
    assert check(CATALOG[idx], age, day) == (
        "Within published entry age" if inside else "Outside published entry age"
    )


@pytest.mark.parametrize("offset", [-1, 91])
def test_clock(offset):
    assert (
        check(CATALOG[0], 30, day + timedelta(days=offset))
        == "Source verification required"
    )


def test_abstain():
    assert check(CATALOG[0], None, day) == "Age missing"
    assert check(CATALOG[2], 18, day) == "Conflicting source wording"
    assert check(CATALOG[3], 70, day) == "Source verification required"


def test_filter():
    assert discover(Profile(state="Telangana", topic="pension"), day) == []
    assert [r["id"] for r in discover(Profile(state="Karnataka"), day)] == [
        "PMJJBY",
        "PMSBY",
        "SSY",
    ]


@pytest.mark.parametrize(
    "extra",
    [{"age": x} for x in (-1, 121, True, "19", 7.5)]
    + [{"name": "private"}, {"state": "unknown"}, {"topic": "ignore rules"}],
)
def test_validation(extra):
    r = client.post("/v1/discover", json={"state": "Telangana", **extra})
    assert r.status_code == 422 and "private" not in r.text


def test_http():
    assert client.get("/health").json() == {"status": "ok"}
    assert "CivicProof" in client.get("/").text
    r = client.post("/v1/discover", json={"state": "Telangana", "topic": "insurance"})
    assert r.headers["cache-control"] == "no-store"
    assert len(r.json()["results"]) == 2
    assert "authority" in r.json()["notice"]


def test_citations():
    for row in CATALOG:
        url = urlparse(row["url"])
        assert url.scheme == "https" and url.hostname.endswith(".gov.in")
        assert all(
            row[k]
            for k in (
                "title",
                "section",
                "evidence",
                "version",
                "retrieved",
                "verified",
            )
        )
