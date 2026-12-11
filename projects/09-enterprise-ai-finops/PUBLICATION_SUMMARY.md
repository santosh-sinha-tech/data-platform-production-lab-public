# ElevateMantra — Enterprise AI FinOps & Cost Intelligence Lab

**APPROVED WITH DISCLOSED LIMITATIONS.** Project 09 is live on Render Free. [Public application](https://elevatemantra-ai-finops.onrender.com/)

Enterprise AI model unit prices omit retries, fallbacks, retrieval, tools, and failed outcomes. The lab uses reproducible synthetic data to compare those costs alongside the quality and latency of actual logical outcomes. FastAPI and Pydantic serve the same-origin dashboard. A deterministic workload generator, profile-based router and evaluator feed a temporary SQLite ledger with exact integer charges. The project uses pytest, Playwright, Docker and an isolated GitHub Actions workflow.

## Five engineering findings

1. **The least expensive passing outcome can come with a material coverage trade-off.** For 120 requests, quality-aware routing spent $0.184018 and passed 100 requests (83.3%). Fixed premium spent $0.492005 and passed 120 requests. Cheapest eligible spent $0.456051 and also passed 120.
2. **A cheap first attempt can produce an expensive workflow.** In the all-complex, 800 ms fixture, cheapest eligible cost $0.008393 per passing outcome versus $0.007011 for fixed premium because recovery attempts were billed. Cheapest eligible exceeded the initial-model latency envelope at the workflow level.
3. **Low expenditure can accompany zero business outcomes.** Under that tight quality and latency envelope, quality-aware admitted no route. Only the $0.01 shared cost remained, and cost per passing outcome was undefined.
4. **Bounded plans trade availability for spend control.** In the constrained 1,000-request scenario across a month boundary, quality-aware had 402 passing outcomes, cheapest eligible 313 and fixed premium 250. With 32 parallel contenders for a 10¢ cap, exactly ten 1¢ reservations succeeded.
5. **Signal correlation matters.** Every labeled anomaly was detected during the 1.3× threshold fixture. Six other signals also fired, including Atlas spend changes co-occurring with token, tool and pricing fixtures. Replayed duplicate events added $0.

[Routing comparisons](results/routing-comparison.md) · [Exact reconciliation](results/cost-reconciliation.md) · [Anomaly fixtures](results/anomalies.md)

## Benchmark and failure evidence

Eighteen runs covered 1,000, 10,000 and 100,000 requests, with two repeats per strategy at each scale. At 100,000 requests, throughput ranged from roughly 3,594 to 4,376 logical requests/s, median-of-repeat p99 gateway timings ranged from 0.492 to 0.625 ms, and observed peak process RSS reached 39.6 MiB at that scale. Each 100,000-request strategy repeat deduplicated 33,334 events. Simulated model latency is reported separately. The measured setup, raw samples and rerun command are checked in. [Benchmark report](results/benchmark.md) · [README](README.md)

Thirty pytest cases passed. Playwright verified the stale-result guard and all ten visible injection choices. The failure report records the expected and observed behavior for every required failure. Bandit reported no unsuppressed issues after parameterizing attribution grouping and documenting deterministic pseudo-random use. Python and npm advisory checks reported zero known vulnerabilities. The local Trivy image scan reported no High/Critical findings. The repository audit records exact evidence scope. [Failure evidence](results/failure-scenarios.md) · [Repository audit](../../docs/security-audits/09-enterprise-ai-finops.md)

## Deployment and review

Engineering self-review scored 47/60 initially, 51/60 after local remediation, and 53/60 after the live audit. The Playwright suite and eleven screenshot captures passed over public HTTPS. Warm replays took 3.72–3.91 seconds end to end, above the illustrative two-second target. Render can suspend free services after inactivity. Idle wake-up was not measured and workspace free hours are shared. The lab uses one process, ephemeral SQLite, process-local throttling and simulated profiles. Prices and quality are illustrative. No real provider savings or production SLOs are claimed.

[Public repository](https://github.com/santosh-sinha-tech/data-platform-production-lab-public) · [Live validation status](review/LIVE_VALIDATION_RESULTS.md) · [Public and local screenshots](review/screenshots/README.md) · [Scorecard](review/REVIEW_SCORECARD.md)
