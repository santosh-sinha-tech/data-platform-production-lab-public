## 1. Requirements
Reproduce paired decisions and stop unsafe exposure. Fail closed on incomplete evidence.
## 2. Technology Options
Compare an embedded simulator with a queue and managed database.
## 3. Decision Matrix
|Option|Operating cost|Concurrent writers|Recovery|
|---|---|---|---|
|Embedded|Low|Single startup writer|Recompute|
|Managed|Variable|Many|Restore logs|
## 4. Final Selection
FastAPI reads fixed Python results. SQLite records transitions transactionally. JavaScript steps through the trace.
## 5. Sizing Calculations
Illustrative daily run of 100k pairs at 300 bytes per pair needs 30 MB daily or 900 MB per 30 days. Four parallel jobs at 340 MB each would need about 1.36 GB before headroom. Public startup instead evaluates 2,575 pairs serially.
## 6. Deployment Architecture
Render TLS ingress → one unprivileged Uvicorn process → memory database. Rebuild from pinned fixtures on restart. No external inference.
## 7. Security
Only fixed GET resources. See [threat model](threat-model.md).
## 8. Operational Observability
Health confirms startup. Ledger timestamps and gate traces explain decisions. Proposed alerts cover startup errors and sustained 429 rates.
## 9. Failure Modes
Failed transactions abort startup. Process loss erases history. Load can exhaust the shared request budget.
## 10. SLOs & Runbooks
Proposed warm health target of 99% monthly. On failure inspect container startup and fixture hashes, restore last verified image and repeat smoke checks. Never weaken approval thresholds during recovery.
## 11. Cost Model
Hypothetical $0.001 per execution makes 100k paired cases $200 per run and three repeats $600. Shadow adds $1 per thousand requests. A hypothetical $0.02 hourly worker costs $14.60 for 730 hours. No paid services required.
## 12. Trade-offs
Fixed outcomes improve repeatability but miss semantic errors and real traffic correlations. Memory storage excludes durable audit guarantees.
## 13. Scale Evolution
Move signed datasets to immutable storage, split calibration and sealed evaluation roles, persist transitions with database locks and require enterprise identity for promotion.
