# Architecture • 0.2

CivicProof owns citizen requests and policy. AgentProof owns reusable recording, replay, measurement and job infrastructure. A private FastAPI host mounts both. The SDK can be installed separately from its own wheel. Its tests passed in a fresh virtual environment with no application installed.

```mermaid
flowchart LR
    UI[Citizen portal] --> P[Typed profile]
    P --> D[Synthetic document check]
    D --> S[Catalogue discovery]
    S --> E[Age rules]
    E --> L[Localized templates]
    L --> V[Evidence check]
    V -->|approved| UI
    V -->|first transient failure| F[One fallback]
    F --> S
    V -->|persistent| H[Withhold for review]
    V -->|optional| J[Local judge veto]
    P -.-> A[AgentProof recorder]
    S -.-> A
    E -.-> A
    V -.-> A
    A --> T[(Execution reports)]
    T --> R[Timeline and recorded replay]
```

LangGraph runs sequential typed nodes. Each invocation uses a fresh thread ID. SQLite checkpoints contain public scheme data, decisions and routing state. The profile stays in memory. Restarting from the checkpoint after a process crash is not exposed. Each execution is a JSON report row keyed by ID with an indexed start timestamp. SQLite is the default. The full Compose profile uses PostgreSQL and a separate vector table. The search fallback uses the trusted catalogue. Exact query caching is bounded to 128 entries and reset on process restart. Restart after catalogue updates.

AgentProof compares recorded outputs with the application reference, permitted tool, validation flag and error status. It records stage offsets and elapsed times, omitting input arguments. The reference uses the same rule implementation at runtime. Independent expected age bands exist only in evaluate.py. The optional judge can veto the response but cannot grant eligibility. A mismatch or unavailable judge holds the response. Review status does not create a staffed review queue.

## Target workflow (planned)

```mermaid
flowchart TD
 UI[Citizen] --> API[FastAPI coordinator]
 API --> P[Profile validator]
 P -->|uncertain| UI
 P -->|confirmed| D[Keyword + vector discovery]
 D --> E[Deterministic rules]
 D --> V[Source and freshness review]
 E --> C[Claim and citation checks]
 V --> C
 C -->|unsupported| H[Withhold and queue editor review]
 C -->|supported| T[Localized templates]
 T --> N[Check numbers and links]
 N -->|changed| F[Original language fallback]
 N -->|pass| R[Cited response]
 API -. redacted events .-> A[AgentProof offline evaluation]
```

A checkpoint stores the last completed step. Give jobs a unique idempotency key so retries cannot duplicate the same write. Limit transient retries to two with jitter and one critic revision, within a shared deadline. Never retry a policy rejection. Keep model tools read-only. Retrieved text is data. Record sanitized tool fixtures for replay and label new provider calls as live runs.

## Planned PostgreSQL model

```mermaid
erDiagram
 SCHEME ||--o{ VERSION : has
 VERSION ||--o{ RULE : defines
 RULE ||--|{ EVIDENCE : cites
 CHUNK ||--o{ EVIDENCE : supports
 SOURCE ||--o{ CHUNK : contains
 CHUNK ||--o{ EMBEDDING : encodes
 RUN ||--o{ STEP : records
 STEP ||--o{ TOOL_CALL : invokes
 STEP ||--o{ CHECKPOINT : saves
 DATASET ||--o{ TEST_CASE : contains
 TEST_CASE ||--o{ RESULT : measures
 RUN ||--o{ RESULT : produces
```

Use UUID primary keys and foreign keys along each edge. Unique scheme/version, document hash/section/ordinal, chunk/model revision and run/step/attempt. Index jurisdiction and active versions, then GIN for text and pgvector for embeddings after measuring scans. Approve a version and its evidence in one transaction. Separate editor roles and audit events from anonymous sessions. Initially persist no citizen data. Plan expiring checkpoints, access controls and deletion tests before adding stored profiles.
