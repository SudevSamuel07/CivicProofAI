# Architecture

Today the browser posts a typed profile to FastAPI. The pure Python engine selects jurisdiction plus exact topic tokens from four curated records and compares integers. The response itself carries the evidence. No external calls, persistence or generative model on this path.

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

