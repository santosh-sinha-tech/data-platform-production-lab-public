# Architecture review

## 1. Requirements

Independently authorize synthetic retrieval and downstream disclosure. The same service demonstrates both model ingress and end-user egress. Accept only finite scenario and policy selectors and make simulated identities explicit in the UI.

## 2. Technology Options

Presidio with spaCy provides an extensible NLP recognizer ecosystem. Deterministic patterns require fewer resources and work well for the narrow synthetic formats. A remote LLM exercises real provider behavior and introduces credentials, cost, retention, and network variability.

## 3. Decision Matrix

| Option | Pattern control | Semantic recognition | Runtime footprint | External data boundary |
|---|---|---|---|---|
| Regex with NFKC | Explicit | Limited | Low | None |
| Presidio and spaCy | Customizable | Model-dependent | Higher | None with local models |
| Provider-based recognition | Provider-dependent | Potentially broad | Remote | Requires provider review |

## 4. Final Selection

FastAPI and Pydantic validate requests. Pattern recognition uses fixed confidence weights. SQLite and Fernet hold encrypted mappings for a single request. A local model simulator returns predetermined chunks. Low-cardinality in-process counters and timing events supply observability without a collector.

## 5. Sizing Calculations

These illustrative figures assume 5× average peak, 25 peak requests/s per 1-vCPU/1-GiB replica, at least two replicas, 1 KiB of audit per request, 30-day retention, 20 KiB round-trip traffic, and 730 hours/month. They exclude actual model compute, indexes, and replication. Capacity = max(2, ceil(peak/25)). Audit GB = daily requests × 1,024 × 30 / 10⁹. Peak Mb/s = peak × 20,480 × 8 / 10⁶. Illustrative cost uses $0.05/replica-hour and $0.10/GB-month plus $0.05/GB for half of the modeled traffic. These are planning inputs.

| Requests/day | Peak rps | Replicas/vCPU | GiB | Audit GB/day | Retained GB | Peak Mb/s | USD/month |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 10,000 | 0.58 | 2 | 2 | 0.010 | 0.307 | 0.095 | 73.18 |
| 100,000 | 5.79 | 2 | 2 | 0.102 | 3.072 | 0.948 | 74.84 |
| 1,000,000 | 57.87 | 3 | 3 | 1.024 | 30.720 | 9.48 | 127.93 |
| 10,000,000 | 578.70 | 24 | 24 | 10.240 | 307.200 | 94.81 | 1,060.32 |

## 6. Deployment Architecture

```mermaid
flowchart LR
    B[Browser] -->|HTTPS| E[Hosting TLS edge]
    E --> C[Non-root single-process container]
    C --> V[Request-local SQLite and Fernet vault]
    C --> M[Local model simulator]
    C --> H[Health and aggregate counters]
```

```mermaid
flowchart LR
    A[Agent fixture] --> I[Simulated identity and tenant context]
    I --> R[RAG, MCP or API fixture]
    R --> P[Pre-model classifier and policy]
    P --> L[Model simulator]
    L --> O[Bounded whole-response inspection]
    O --> U[Authorized response]
    P --> T[Metadata audit events]
    O --> T
```

## 7. Security

Tenant isolation precedes fixture exposure. The selector changes a simulation identity. Enterprise identity needs authenticated claims and explicit destination trust. Rule actions apply to normalized spans. Failure aborts disclosure, and administrative mutation has no public route. See the [threat model](threat-model.md).

## 8. Operational Observability

Observe health, aggregate decision and error counters, and per-run classification, policy, tokenization and gateway durations. Offline metrics track annotation disagreement. Counters reset on restart. A production collector needs authenticated export and retention rules.

## 9. Failure Modes

Classifier and policy outages hold the model invocation. Output buffering prevents release of incomplete chunks. Tenant and vault violations stop disclosure. Review the [failure evidence](../results/failure-scenarios.md) for individual cases.

## 10. SLOs & Runbooks

Suggested enterprise SLOs are 99.9% gateway availability and ≤50 ms p95 security overhead at the agreed load. Treat any confirmed unauthorized disclosure as an incident. The public free-tier demo has cold starts and no production SLO. See the [runbooks](runbooks.md).

## 11. Cost Model

Demo target is a free single instance at $0 compute/month within allowances. Illustrative enterprise costs cover gateway compute, audit storage and modeled egress. Add storage replication, backups, ingress/WAF, KMS, CI, telemetry, support and model inference before budgeting.

## 12. Trade-offs

Patterns are easy to inspect and reproduce. Their coverage is bounded and context-sensitive. Holding the complete response delays first byte. A global limiter protects the instance while allowing a single client to exhaust its shared budget.

## 13. Scale Evolution

Introduce verified OIDC claims, durable signed policy snapshots, connector-specific schemas, managed encryption keys, distributed quotas and append-only audit storage. Benchmark production payload sizes, multilingual recognition, provider latency and failover before sizing deployment.
