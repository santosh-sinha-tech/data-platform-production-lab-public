# Enterprise AI FinOps architecture

## 1. Requirements

Replay the identical seeded business workload across three strategies. Meter logical outcomes and every billed model attempt, evaluate quality after execution, reconcile cash amounts, and prevent concurrent reservations from exceeding tenant and application ceilings. The public demo needs bounded anonymous input, no external AI calls and no customer data.

## 2. Technology Options

SQLite provides transactional local isolation and the simplest free deployment. PostgreSQL supports durable shared state, independent readers, and multi-instance writers. Event streaming plus a warehouse supports ingestion independently of analytical queries and provides stronger replay economics at enterprise volume, but adds identity, ordering, outbox and operational requirements.

## 3. Decision Matrix

Scores are design judgments, with 5 most favorable for this project.

| Option | Transactional budget | Free isolated lab | Reproducibility | Distributed scale |
| --- | ---: | ---: | ---: | ---: |
| Python + SQLite | 5 | 5 | 5 | 1 |
| Python + PostgreSQL | 5 | 3 | 4 | 4 |
| Queue + transactional budget service + warehouse | 5 | 1 | 3 | 5 |

## 4. Final Selection

FastAPI and strict Pydantic settings invoke a bounded thread-pool replay. Generator → routing and cost quote → atomic SQLite reservation → model/tool simulation → outcome evaluation → atomic metering and reconciliation → dashboards. Each strategy uses a new database and the same workload seed. Evaluator random draws are keyed by seed, logical ID, model and attempt ordinal. Routing can inspect profiles and prices only. Fixed premium uses up to two premium executions. Cheapest eligible selects by price among models that meet initial latency and can retry once and fall back once. Quality-aware filters by modeled quality, total simulated latency and minimum scope balance, compares integer expected-cost scores, and can use an affordable single attempt. Its heuristic recovery probabilities derive from the capability profile and expected margin above the quality threshold.

## 5. Sizing Calculations

Illustrative capacity planning assumptions are 1.5 usage events per logical request, 1 KiB per event including index headroom, 30 days hot retention, 5× peak-to-average traffic, 2,000 sustained event writes/s per worker, a floor of two workers for availability, $45 per worker-month and $0.10 per GiB-month. Rates are hypothetical, with compute and hot event storage only. Each worker count is max(2, ceil(peak events/s ÷ 2,000)). Daily events are daily requests × 1.5. Average throughput is daily events ÷ 86,400. Storage in GiB is daily events × 30 ÷ 1,048,576.

| Requests/day | Events/day | Avg events/s | Peak events/s | Hot GiB | Workers | Compute + hot storage/mo |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10,000 | 15,000 | 0.17 | 0.87 | 0.43 | 2 | $90.04 |
| 100,000 | 150,000 | 1.74 | 8.68 | 4.29 | 2 | $90.43 |
| 1,000,000 | 1,500,000 | 17.36 | 86.81 | 42.92 | 2 | $94.29 |
| 10,000,000 | 15,000,000 | 173.61 | 868.06 | 429.15 | 2 | $132.92 |

This model excludes model inference, backups, replica storage, cross-zone egress, observability, durable queue and database service minimums. Hot replicas can multiply the storage requirement. The cap bottleneck is skewed scope write contention, which an event throughput average does not capture. Use [local benchmark evidence](../results/benchmark.md) for the lab only.

## 6. Deployment Architecture

A same-origin static frontend and bounded JSON API run in a single non-root Uvicorn process. Every strategy run writes an isolated temporary SQLite WAL. Reports are computed before cleanup. The benchmark results are shipped as a static JSON file. Docker Compose provides a read-only filesystem, constrained worker resources and a dedicated tmpfs. A separate Render free service can terminate HTTPS without changing existing service configurations.

## 7. Security

See the [threat model](threat-model.md). No real tenant identity is accepted by the public API. Strict schema and body limits, bounded concurrency, rate limits and fixed static asset routes restrict anonymous input. The browser uses text nodes for result data, same-origin requests, a restrictive CSP and no cross-origin sharing. Budget and allocation queries use server-assigned keys and parameter binding.

## 8. Operational Observability

The health endpoint measures process up-state. Scenario output includes execution totals, simulated model p50, real gateway p50/p95/p99, warning counts, remaining hold checks, and spend reconciliation. The measured gateway includes quote, reservation, model simulator and settlement wall time. It excludes report aggregation and HTTP transport. Attempt rows carry measured processing offsets, and output records full logical gateway timing. Internal exceptions are logged server-side. HTTP errors are fixed messages.

## 9. Failure Modes

A duplicate composite execution ID is charged once. An inconsistent duplicate is rejected. The reservation transaction serializes scope updates, and settlement inserts events and updates all scope balances atomically. A metering write failure retains the reservation so it cannot be spent twice and can be retried with the same events. The public replay fails and discards its temporary database in that case. Missing explicit prices fail validation. Route rejection and upstream or evaluation failure produce distinguishable statuses. Reconciliation mismatches are surfaced as invariants. See [failure evidence](../results/failure-scenarios.md).

## 10. SLOs & Runbooks

Candidate service objectives are 99% successful submissions for valid traffic below the lab rate ceiling (weekly), warm P95 under 2 seconds for default 120-request runs, zero unexplained reconciliation differences, and zero ceiling overshoots. These are targets. Neither the local benchmark nor the free host provides an availability SLO. On sustained 429/503, check process and proxy traffic before adjusting limits. On 500, inspect classified server logs and rerun one fixed seed before serving a release. On reconciliation or budget invariant failure, pause publication, preserve sanitized fixture evidence, compare the ledger with each scope independently, and rerun failure and concurrency tests after correction. On idle startup delay, record first and warm timings separately.

## 11. Cost Model

Rates use integer nanodollars per token ($1 per million equals 1,000 nanodollars per token). Attempt cost = (input − cached) × input rate + cached × cached rate + output × output rate + retrieval charge + tool invocation count × tool rate. Direct spend = sum of unique attempt costs. Total expenditure = direct spend + configured shared cost. Shared cost is distributed equally or by direct spend across tenants with attempts, with integer remainder assignment. If no attempts exist, shared spend remains unallocated.

Cost per logical request = total ÷ all submitted IDs. Cost per successful request = total ÷ distinct completed logical IDs, including completed IDs below the quality threshold. Cost per quality-passing outcome = total ÷ distinct completed IDs passing the threshold. Divide-by-zero metrics are undefined. Pass rate = passing logical IDs ÷ all submitted logical IDs. Cost by tenant, app, workflow or model = group sum of direct attempts in that view. Model quality = mean evaluated attempt score. Failed-request spend = all direct attempts for logical IDs with failed terminal execution/evaluation. Completed-request and quality-failing completed spend are shown separately. Retry/fallback percentages = flagged attempt spend ÷ direct total. A fallback is also a retry, while retrieval and tools are components of every applicable attempt. Never add overlapping views. Budget utilization = direct spend ÷ sum of observed daily tenant ceilings. Per-scope utilization = scope spent ÷ scope ceiling. Projected expenditure = total ÷ replay days × 30. Scenario delta = injected cheapest-strategy total minus matched clean replay total. Simulated p50 is median cumulative attempt latency among executed workflows.

Reservation = sum of quoted attempt costs in the entire bounded plan. Available = minimum across tenant/app × UTC day/month of (ceiling − spent − held). Committing actual charges releases reserved minus actual. Attempts above the quoted bound are rejected by settlement. A production provider could bill outside the cap. Provider contracts, maximum token/tool limits, headroom, deferred billing reconciliation and alerts are needed to enforce comparable hard limits.

## 12. Trade-offs

Per-run isolation simplifies privacy, reproducibility and cleanup at the expense of retained state. SQLite serializes writers, throughput varies with local I/O, and rate limiting is process-local. Simulation assumes quote equals each executed attempt cost. The retry bound is known up front. Static threshold alerts can overfire when correlated scenarios move several metrics or miss small changes. Quality estimates produce policy denials and actual evaluation failures. Public model labels and quality profiles are illustrative abstractions.

## 13. Scale Evolution

For durable customer use, move reservations and unique event IDs to a transactional multi-instance store with authenticated tenant claims and immutable pricing snapshots. Use a transactional outbox and durable queue for analytics. Partition by time and tenant where beneficial, detect hot tenants and backpressure, enforce provider limits, and reconcile periodically with billing exports. Select storage, retention, encryption and recovery controls based on tenancy and residency requirements. Benchmark skew and contention on each production tier before adopting capacity or cost targets.
