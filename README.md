# CivicProof AI

An independent scheme explorer for India. It helps a reader check one condition at a time and see when the evidence is too weak to rely on. This English prototype offers no eligibility decision, application service or AI inference.

[Product brief](docs/PRD.md) · [Architecture and diagrams](ARCHITECTURE.md) · [Decisions](DECISIONS.md) · [Roadmap and verification](PROJECT_STATUS.md)

## Windows quick start

From the repository root with Python 3.13 and PowerShell. Skip the first two commands in the prepared workspace.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app.main:app --no-access-log
```

After starting Uvicorn, open the address printed in your terminal on the same computer. Each developer runs a separate local instance. Use only fictional data. Append `/docs` for interactive API documentation. No keys or environment file needed. If port 8000 is occupied check /health for an existing instance or append --port 8001. Stop with Ctrl+C. For container testing start Docker Desktop and run docker compose up --build instead, then docker compose down. A missing Linux engine pipe means Docker is unavailable.

In a second PowerShell window, paste the address printed by Uvicorn when prompted. The benchmark uses the default port 8000.

```powershell
$baseUrl = (Read-Host "Local server address").TrimEnd("/")
Invoke-RestMethod "$baseUrl/health"
(Invoke-RestMethod "$baseUrl/v1/discover" -Method Post -ContentType application/json -Body '{"state":"Telangana","age":52}').results | Format-Table id,result
.\.venv\Scripts\python.exe benchmark.py
```

During the review window, 52 falls outside the [PMJJBY](https://www.financialservices.gov.in/pradhan-mantri-jeevan-jyoti-bima-yojana-pmjjby) entry band and inside the [PMSBY](https://financialservices.gov.in/pradhan-mantri-suraksha-bima-yojana-pmsby) band. Neither checks account, consent, renewals or other conditions. [Telangana](https://suryapet.telangana.gov.in/scheme/kalyana-lakshmi-scheme/) has ambiguous wording and the [Karnataka report](https://revenue.karnataka.gov.in/uploads/media_to_upload1712395448.pdf#page=80) needs updating. Review flags are intentional. If all checks are withheld, inspect the system date and review the sources before updating timestamps.

## Baseline

| Path | Requests | Failures | P95 |
|---|---:|---:|---:|
| Local POST /v1/discover | 30 | 0 | 24.533 ms |

Three passes over ten synthetic profiles, one client, new connections, four in-memory entries, no cache or model. Nearest-rank P95 is the 29th sorted successful duration. Failure means transport, response parsing or count check failed. This short sample cannot predict concurrent load or answer quality. [Raw timings](docs/baseline.json) and [machine](DECISIONS.md).

## Repository map

```text
civicproof-ai/
  app/
    main.py          FastAPI routes
    engine.py        selection and age rules
    catalog.json     evidence and versions
    index.html       citizen interface
  tests/test_demo.py
  docs/
    PRD.md
    baseline.json
  .github/workflows/test.yml
  benchmark.py
  requirements.txt
  Dockerfile
  compose.yaml
  .dockerignore
  .env.example
  .gitignore
  README.md
  ARCHITECTURE.md
  DECISIONS.md
  PROJECT_STATUS.md
```

## Publication after owner approval only

From the existing local Git checkout run the following after reviewing tracked files. For an extracted ZIP first run git init -b main, git add . and git commit -m "feat: add cited scheme screening demo" as separate commands. Use browser authentication and confirm the intended account. No license has been selected.

```powershell
gh auth login --web
gh auth status
git ls-files
gh repo create SudevSamuel07/civicproof-ai --public --source=. --remote=origin --push
```

Publishing source does not host the API. Keep the server on loopback until public deployment safeguards are reviewed.

