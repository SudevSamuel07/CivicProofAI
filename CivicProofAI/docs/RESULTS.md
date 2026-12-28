# Engineering measurements • 0.2

Windows 11, i5-1240P, 16 logical processors, 15.7 GiB usable RAM, Iris Xe, Python 3.13.1. Single machine. [Test log](test-results.txt) reports 146 passing tests and 379/406 statements covered (93.35%) in app and agentproof. The coverage scope excludes tests, worker entry point, benchmarks, browser code and container configuration.

## Paired workflow experiment

[Raw outcomes and versions](experiment.json). Each mode ran once on the same 1,020 profiles (2 states × 3 languages × 85 age values including unknown × 2 topics). The date is fixed to the original catalogue snapshot. One in eight cases is clean. The others cycle through simulated timeout, model failure, unsupported text, invalid arguments, database interruption, missing retrieval and persistent bad text. Fault assignment follows case order and is correlated with topic. This deliberately difficult mix cannot estimate production incidence.

| Measure | Stop on failure | One repair allowed |
|---|---:|---:|
| Completed with expected IDs and age codes | 128 | 893 |
| Withheld | 892 | 127 |
| Recorded check decisions reproduced | 1,020 | 1,020 |
| P50 / P95 / P99 ms | 4.898 / 9.609 / 11.602 | 5.916 / 10.962 / 13.386 |
| Runs per second | 183.02 | 151.14 |
| Elapsed seconds | 5.573 | 6.749 |
| Exact retrieval cache hits / lookups | 761 / 765 | 761 / 765 |

All 765 transient cases completed after repair. Both modes withheld persistent failures. Completion rose from 12.55% to 87.55% at higher latency. Incorrect releases under the synthetic ID, age-code and citation-domain checks were zero in both runs. A retry can recover from an injected failure because the harness clears that fault on the second attempt. The result is a routing test. Replay compares stored tool outputs with recorded references, without reproducing live model behavior.

P95 uses nearest rank. Workflow timings include graph construction but exclude HTTP and disk persistence. Each single-thread run starts with an empty cache. CPU is process utilization over the interval and RSS is end-of-run memory. The rules oracle is manually specified for this small snapshot. Translation references share the renderer. Citation checks validate configured URLs and domains, without independently verifying entailment. There is no human-rated accuracy estimate, inference cost reduction or before/after groundedness score. No model tokens were consumed.

## Other experiments

- [HTTP](http.json) measured 30 sequential fresh connections, 10 profiles × 3 passes with checkpoint and trace writes. Zero failures and 100.71 ms P95. The prior 24.533 ms result in baseline.json measured a smaller endpoint without tracing. No controlled speedup claim.
- [Queue](batch.json) completed 50 submissions in 13.073 s with four peak concurrent tasks, no missing results and no duplicate evaluations. This uses Celery threads in one process, an in-memory broker and FakeRedis. Successful processing includes withheld outcomes. No real worker crash or Redis outage was tested.
- [Retrieval](retrieval.json) compares top-one hits divided by 12 built-in vocabulary probes, single pass, empty cache per query. Exact keywords matched 4, concept vectors and reciprocal rank fusion matched 12 each. These probes intentionally exercise hand-coded synonyms and are unsuitable for generalization claims. PostgreSQL scoring and learned embeddings were not benchmarked.
- [CI checks](../.github/workflows/test.yml) fail on coverage below 85%, deterministic output regressions, unsafe synthetic releases, unsuccessful recovery, replay differences, excess steps, extra tokens or lost hybrid probe hits. Hosted CI has not run.

## Defensible résumé paragraph

Built CivicProof AI with FastAPI and LangGraph to deliver English, Hindi and Telugu guidance across four welfare records, including two deterministic entry-age checks. Developed AgentProof as an independently installable Python SDK for tracing, recorded-check replay and regression testing. In a paired 1,020-case synthetic fault experiment, bounded recovery completed 765 additional cases while withholding all 127 persistent failures. Verified the application and SDK with 146 automated tests and 93.35% statement coverage.
