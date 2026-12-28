# CivicProof AI and AgentProof • milestone 2

The initial roadmap below is a release checklist. Partial implementation now spans phases 1–8. The public release remains pending.

- [x] Independent AgentProof source, installable wheel, CLI, recording SDK, REST router, SQLAlchemy execution table, stage replay and regression helpers.
- [x] LangGraph workflow with one repair, synthetic document consistency, localized outcome templates, SQLite checkpoints and trace inspection.
- [x] Local Celery batch, paired fault experiment, development retrieval probes and HTTP timing. See docs/RESULTS.md and raw JSON.
- [x] 146 tests passed with 93.35% statement coverage. Three SDK tests also passed in an isolated installation with one Starlette HTTPX deprecation warning.
- [ ] Docker engine unavailable after startup attempts. Both Compose configurations parsed. Verify PostgreSQL, pgvector, real Redis/Celery, OTLP collection, Grafana and hosted CI. No distributed benchmark yet.
- [ ] Harden dashboard access, retention, redaction and checkpoint recovery. Add external integrations, held-out retrieval queries, independent human-labelled claims, translation review, OCR and a larger verified catalogue. Local judge adapters were tested with mocked HTTP only.
- [ ] Prior to any publication review Git author metadata, license, package naming and release approvals. No publication or paid deployment performed.

## Checklist and release gates

- [x] Week 1 / phase 0: assess hardware, document requirements and decisions, initialize Git, install dependencies and exercise a cited local flow.
- [x] Week 1 / phase 1: health and discovery API, synthetic portal, strict validation, unit and HTTP tests.
- [ ] Week 1–2 / phase 1: run container and CI, PostgreSQL migrations, editor authentication, roles, audit events and integration tests.
- [ ] Week 2 / phase 2: recheck primary documents, version 10–15 schemes, capture exceptions, application links and document lists, implement nested predicates, dates and missing facts. Add human review.
- [ ] Week 3 / phase 3: ingest allowed HTML/PDF, chunk by section, evaluate keyword, vector and fused rankings on held-out queries. Report Recall@5, MRR, nDCG, citations and latency.
- [ ] Week 4 / phase 4: bounded graph, profile confirmation, checkpoints, claim verification, mock and second provider, fallback, English/Telugu/Hindi consistency.
- [ ] Week 5 / phase 5: Redis and Celery jobs, cancellation, deduplication, backoff, dead letters, recovery drills and cache invalidation.
- [ ] Week 6 / phase 6: AgentProof registry, redacted traces, tool checks, replay versus live, labelled regression suite, cost and quality gates.
- [ ] Week 7 / phase 7: responsive citizen, editor, trace and evaluation interfaces, OpenTelemetry, Prometheus, Grafana and accessibility testing.
- [ ] Week 8 / phases 8–9: load, security and failure tests, coverage, backups and restore drill, approved publication, demo, documentation and evidence-based interview materials.
- [ ] Later: 30–50 schemes, 1,000 scenarios, Kannada, isolated OCR, reranking, usability study and production infrastructure. Treat all targets as unmeasured until tested.

## Continuation prompt

Read PROJECT_STATUS.md, ARCHITECTURE.md, DECISIONS.md and docs/RESULTS.md. Keep agentproof independently installable. Run pytest with coverage. Check Docker engine access and validate compose.full.yaml with actual PostgreSQL, pgvector, Redis workers and exported traces. Keep live measurements distinct from local substitutes. Do not publish or spend without approval.
