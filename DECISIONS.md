# Engineering decisions

1. Start with a modular monolith. A pure rules function makes boundary tests repeatable. FastAPI and Pydantic enforce the contract. Curated JSON is reviewable in Git. Move to SQLAlchemy, Alembic and PostgreSQL when adding concurrent editors and version history.
2. State filters catalogue scope only. It cannot establish domicile. Age means completed years for this demo. Treat the 90-day review window as a conservative project choice, never an official expiry. Evidence is paraphrased from indexed official excerpts on the workstation date. Verified means excerpt checked, not confirmation that full administrative rules remain current. Confirm originals and amendments before release.
3. Start with static HTML to keep the first run simple. Introduce React and TypeScript when adding editable questionnaires and trace navigation. Compare PostgreSQL full-text retrieval with pgvector and reciprocal rank fusion (combine rank positions across lists). Keep a held-out set untouched during tuning.
4. Prefer LangGraph over a handwritten state machine once branching, review pauses and durable resume justify it. Celery handles delivery and retries across workers, while the graph decides what to do next. Add Redis only after measuring queues. A model may propose fields but cannot change the rule outcome. Use a mock provider first.
5. Host assessment: i5-1240P, 16 logical CPUs, 15.7 GiB usable RAM, about 2.3 GiB available at inspection, Iris Xe, about 178 GiB disk free. Run one worker first. Delay model selection until memory is measured under load. No GPU requirement.
6. Incremental local cost INR 0 excluding existing hardware, electricity and connectivity. A stateless [Render Free](https://render.com/docs/free) preview could cost INR 0 within quotas (750 workspace hours/month, sleeps after 15 idle minutes, ephemeral files). Avoid relying on free storage for checkpoints. Keep distributed services local. Reserve up to INR 2,000 as a ceiling, with no spending or publication authorized. Recheck rates before deployment.

## Portfolio rationale

[RAPiD-Twin](https://github.com/SudevSamuel07/RAPiD-Twin) distinguishes prototypes from validated evidence. Apply the same discipline to eligibility. [Secure AI Execution Engine](https://github.com/SudevSamuel07/secure-ai-execution-engine) already presents sandboxing, so emphasize reproducible recovery here. The public descriptions of [AI Response Evaluation](https://github.com/SudevSamuel07/AI-Response-Evaluation-and-Feedback-System) and [Music Genre Lyric Analyzer](https://github.com/SudevSamuel07/Music-Genre-Lyric-Analyzer) suggest rubric evaluation and classification. Extend that experience with versioned evidence, database design and measured quality gates. These are repository observations, not attribution of individual work. Only the supplied background summary was available.

## Interview prompts

Why withhold a result? Disputed evidence prevents a reliable comparison even when the input is complete. Why measure HTTP separately? A slow provider can mask regressions in validation or database access. Why avoid caching profiles? Reuse public source versions instead, reducing privacy exposure and simplifying invalidation.


## Milestone 2

The initial stack decisions above are historical. LangGraph now coordinates a bounded repair path. AgentProof is a separate Python distribution inside the same source tree so integration changes can be tested together. Keep application policy out of the SDK. A small explicit concept vocabulary makes vector ranking reproducible on CPU but has no learned generalization. Read docs/RESULTS.md for the distinction between offline fault recovery and independent accuracy evaluation.
