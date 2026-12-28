import json
from datetime import date
from pathlib import Path
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

CATALOG = json.loads(
    Path(__file__).with_name("catalog.json").read_text(encoding="utf8")
)


class Profile(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    state: Literal["Telangana", "Karnataka"]
    language: Literal["en", "hi", "te"] = "en"
    document: Literal["sample-18", "sample-52", "sample-70"] | None = None
    age: int | None = Field(default=None, ge=0, le=120)
    topic: Literal["all", "insurance", "pension", "marriage"] = "all"


def check(rule, age, today):
    if rule["status"] == "conflict":
        return "Conflicting source wording"
    days = (today - date.fromisoformat(rule["verified"])).days
    if rule["status"] != "age_checked" or not 0 <= days <= 90:
        return "Source verification required"
    if age is None:
        return "Age missing"
    if age < rule["min"] or (rule["max"] is not None and age > rule["max"]):
        return "Outside published entry age"
    return "Within published entry age"


def discover(profile: Profile, today: date):
    return [
        {**rule, "result": check(rule, profile.age, today)}
        for rule in CATALOG
        if rule["state"] in ("Central", profile.state)
        and (profile.topic == "all" or profile.topic in rule["topic"].split())
    ]
