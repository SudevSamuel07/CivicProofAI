# CivicProof AI

A synthetic welfare discovery demo with an independently installable [AgentProof SDK](agentproof/README.md). Choose Telangana or Karnataka, a topic and an optional age. Guidance is available in English, Hindi and Telugu. The surrounding UI is English. An age comparison cannot establish eligibility.

[Measured results](docs/RESULTS.md) · [Product brief](docs/PRD.md) · [Design](ARCHITECTURE.md) · [Progress](PROJECT_STATUS.md)

## Run on Windows

Use Python 3.13 from the repository root. Skip setup if the prepared environment is present.

```powershell
python -m venv .venv
$py = ".\.venv\Scripts\python.exe"
& $py -m pip install -r requirements.txt
& $py -m uvicorn app.main:app --port 8010 --no-access-log
```

Open the address printed by Uvicorn on that computer. Add /dashboard for stored traces, /docs for the API and /metrics for Prometheus. Try age 52, Telangana and Telugu. Inspect the discovery and verification stages in the dashboard. The replay button checks recorded values without invoking tools. Submit the form again for a fresh execution.

Only use synthetic inputs. The demo stores decisions and public excerpts, which can still reveal information about the profile. Keep it on loopback. The inspector has no authentication. Stop with Ctrl+C. Delete local agentproof.db and checkpoints.db after stopping if you want to discard all local demo traces. No API keys are needed.

## What the system checks

The [PMJJBY](https://www.financialservices.gov.in/pradhan-mantri-jeevan-jyoti-bima-yojana-pmjjby) and [PMSBY](https://financialservices.gov.in/pradhan-mantri-suraksha-bima-yojana-pmsby) records support entry-age comparisons within a 90-day project review window. The [Telangana record](https://suryapet.telangana.gov.in/scheme/kalyana-lakshmi-scheme/) has inconsistent boundary wording. The [Karnataka report](https://revenue.karnataka.gov.in/uploads/media_to_upload1712395448.pdf#page=80) needs review. The demo uses previously curated excerpts. No current authority or live source validation is implied.

POST /v1/discover accepts e.g. `{"state":"Telangana","age":52,"topic":"insurance","language":"hi","document":"sample-52"}`. Optional synthetic text fixtures sample-18, sample-52 and sample-70 check consistency only. A mismatch withholds the response. Never upload documents. This build has no OCR or free-text profile extraction.

## Reproduce

```powershell
$py = ".\.venv\Scripts\python.exe"
& $py -m pytest -q --cov --cov-report=term-missing
& $py evaluate.py
& $py retrieval_bench.py
& $py batch.py
$env:UVICORN_PORT = "8010"
& $py benchmark.py
```

The first three benchmark scripts overwrite their own JSON files in docs. The last command needs the running server and prints timing data. Run tests in a disposable checkout because integration tests add synthetic traces.

## Containers and optional services

Start Docker Desktop. Run `docker compose up --build` for the SQLite profile. For the unverified full local stack, set fresh alphanumeric POSTGRES_PASSWORD and GRAFANA_PASSWORD environment values privately, then run:

```powershell
docker compose -f compose.yaml -f compose.full.yaml up --build
# Second terminal with the same environment
docker compose -f compose.yaml -f compose.full.yaml exec worker python worker.py
docker compose -f compose.yaml -f compose.full.yaml down
```

The full profile seeds pgvector, stores execution reports in PostgreSQL and keeps LangGraph checkpoints in a local volume. Redis holds job results under ap:result:BATCH:INDEX for one day. Inspect ap:dead for exhausted evaluation failures. The worker command submits 50 jobs to two worker slots. Grafana on port 3000 has a provisioned Prometheus source. Explore agentproof_calls_total and agentproof_duration_seconds_count. Jaeger uses port 16686. No prebuilt Grafana panels. Stop other services using the same ports first. Named volumes survive shutdown.

The optional judge uses local OpenAI-compatible chat endpoints only. Set JUDGE_URL_1 to the full local HTTP chat completions endpoint and JUDGE_MODEL_1 to its installed model name. Use suffix 2 for fallback. A rejection or two unavailable endpoints withhold the answer. Only approved public claim fields are sent. Timeouts cannot guarantee a hard wall-clock cutoff. Reported usage covers the successful call only. Pricing defaults to zero for local endpoints. No live model was benchmarked.

## Package boundary

The agentproof directory owns its own pyproject, README, tests, trace model, API, CLI, judge, jobs and evaluation utilities. Install from source with `python -m pip install ./agentproof`. The app directory owns the catalogue, retrieval, translations, workflow, FastAPI host and browser pages. worker.py binds the queue to the CivicProof evaluation dataset. No GitHub publication, public endpoint or license is implied.
