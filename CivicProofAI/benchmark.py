"""Local, sequential HTTP measurements. Run against a separate Uvicorn process."""
import os
import json
import platform
from importlib.metadata import version
from math import ceil
from time import perf_counter
from urllib.request import Request, urlopen

profiles = [{"state": state, "age": age}
            for state in ("Telangana", "Karnataka") for age in (17, 18, 51, 70, 71)]
samples = []
errors = []
start = perf_counter()
for repeat in range(3):
    for index, profile in enumerate(profiles):
        request = Request("http://127.0.0.1:"+os.getenv("UVICORN_PORT","8000")+"/v1/discover", json.dumps(profile).encode(),
                          {"Content-Type": "application/json"})
        before = perf_counter()
        try:
            with urlopen(request, timeout=3) as response:
                result = json.load(response)
            if len(result["results"]) != 3 or not result.get("execution_id"):
                raise ValueError("Unexpected count")
            samples.append(round((perf_counter() - before) * 1000, 3))
        except (OSError, ValueError, KeyError) as exc:
            errors.append([repeat, index, type(exc).__name__])
duration = perf_counter() - start
print(json.dumps(dict(platform=platform.platform(), python=platform.python_version(),
                      packages={p: version(p) for p in ("fastapi", "uvicorn", "pydantic")},
                      model=None, concurrency=1, repetitions=3, profiles=profiles,
                      requests=30, elapsed_seconds=duration, failures=errors,
                      raw_ms=samples, p95_ms=sorted(samples)[ceil(.95*len(samples))-1]
                      if samples else None), indent=2))
raise SystemExit(bool(errors))
