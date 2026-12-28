# CivicProof AI • milestone 1

Phase 0 planning and first vertical slice delivered. Phase 1 backend foundation in progress. Eight weeks at roughly 15–20 hours per week is a planning assumption for a narrow portfolio MVP. Full production operations, 50 schemes, extensive multilingual review and a real study likely need further cycles.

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

## Evidence and limits

22 pytest cases passed on Windows with one Starlette HTTPX deprecation warning. pip check, JavaScript syntax and Compose configuration passed. GET health and POST screening verified on loopback. [Raw benchmark](docs/baseline.json) records 30 requests, zero failures and P95 24.533 ms. No model or accuracy evaluation. Docker engine unavailable, browser interactions, Linux build and hosted Actions untested. GitHub CLI authentication check unsuccessful. No remote, publication or cloud deployment. Four excerpts only, two active age checks. See DECISIONS.md for source and hardware limitations.

## Continuation prompt

Read PROJECT_STATUS.md, ARCHITECTURE.md and DECISIONS.md in civicproof-ai. Run pytest, preserve the cited demo, then implement phase 1 versioned PostgreSQL storage and migration tests. Verify Docker availability before starting services. Keep profiles synthetic and ask before publishing or spending.

