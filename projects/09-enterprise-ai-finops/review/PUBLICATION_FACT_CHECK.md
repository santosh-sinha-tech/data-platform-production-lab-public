# Project 09 publication fact check

**Verdict — APPROVED WITH DISCLOSED LIMITATIONS.** The deployment was accessible and the claims below reconcile with the code, recorded results, and current checks. Publish the economic figures as results from named synthetic scenarios with their baselines and trade-offs. No application change was required.

Verified December 11, 2026 IST against the live Render Free service and the application at GitHub main commit `3f27b6d862759b73e7509455f27e6f1285ce2723`. Chrome 158 through Playwright received HTTP 200 from the landing page, `/health`, and both scenario replays. The dashboard rendered with zero browser errors. The live default replay returned the recorded economics. A separate live replay with the monthly application cap set to 1¢ produced 73 quality-aware budget rejections, and the dashboard reported reconciled allocation and zero remaining holds. [Live application](https://elevatemantra-ai-finops.onrender.com/) · [Earlier live audit](LIVE_VALIDATION_RESULTS.md)

## First-time executive review

The executive overview pairs total expenditure, pass rate, passes out of submitted requests, and cost per passing outcome with a selectable spend baseline. It labels prices, model quality, and model latency as simulated. The default delta is a dollar difference from the selected strategy. The routing table puts spend, pass rate, cost per pass, and both rejection counts together for all three strategies. Rejection counts require scrolling to that table from the executive overview. The overview also reports a separate cost per completed request. Completion can include results that fall below the quality threshold. Attribution reports passing **attempts**, while the executive and routing metrics count passing **logical requests**. The public wording supports scenario comparisons and gives no guaranteed savings rate. [Overview and simulation caption](../static/index.html) · [Dashboard metrics](../static/lab.js) · [Denominators and spend](../finops/report.py)

## Verified numerical claims

Percentage calculations use exact ledger totals from replaying the recorded settings with seed 42. The report rounds dollar amounts for display. Total expenditure includes direct charges for executed attempts and the shared cost.

| Claim | Source and calculation | Interpretation and qualification |
| --- | --- | --- |
| **62.6% lower simulated expenditure** | [Default replay](../results/routing-comparison.md) and [exact ledger totals](../results/cost-reconciliation.md). Quality-aware versus fixed premium, `1 − 0.184018440 / 0.492004700 = 62.598%`. | 120 submissions under default settings. Quality-aware passed 100 versus 120. Simulated rates and spend, with unequal pass counts and different policies. |
| **55.1% lower cost per quality-passing outcome** | [Default replay](../results/routing-comparison.md) and [denominator](../finops/report.py). `1 − (0.184018440 / 100) / (0.492004700 / 120) = 55.118%`. | Total spend per passing logical outcome. Report it alongside the lower pass rate and the baseline. |
| **Pass rate declined from 100% to 83.3%** | [Default replay](../results/routing-comparison.md). `120 / 120 = 100%` and `100 / 120 = 83.33…%`. | Fixed premium to quality-aware, down 20 passing requests or 16.7 percentage points. All submissions form the denominator. Neither strategy recorded a budget or policy rejection in this case. |
| **19.7% higher cost per passing outcome for cheapest eligible** | [Complex replay](../results/routing-comparison.md) and [scenario settings](../scripts/reports.py). `(0.998820720 / 119) / (0.841264200 / 120) − 1 = 19.726%`. | Cheapest eligible versus fixed premium on 120 entirely complex requests with an 800 ms setting. Cheapest eligible applies that limit to its first attempt only. Its executed workflows had a 3,200 ms simulated p50 versus premium's 1,920 ms. |
| **60.8% more passing outcomes under budget pressure** | [Budget replay](../results/routing-comparison.md) and [scenario settings](../scripts/reports.py). `(402 − 250) / 250 = 60.8%`. | Quality-aware versus fixed premium across 35 days and 1,000 submissions under 20¢ tenant and 5¢ application caps. Pass rates were 40.2% and 25.0%, with 504 and 750 budget rejections. Cheapest eligible passed 313. Different reservation sizes affect admission. |
| **Zero passing outcomes under the restrictive quality and latency scenario** | [Complex replay](../results/routing-comparison.md), [settings](../scripts/reports.py), [defaults](../finops/workload.py), and [route selection](../finops/gateway.py). `0 / 120 = 0%` with 120 policy rejections at quality threshold 76 and an 800 ms latency setting. | Quality-aware only. Every request was complex. The $0.01 shared cost remained and cost per pass was undefined. The other strategies passed 120 and 119 with different latency enforcement. |
| **Ten one-cent reservations succeeded out of 32 contenders** | [Concurrency test](../tests/test_lab.py#L42) and [transactional reservation](../finops/ledger.py). `10 × $0.01 = $0.10`. The test asserts 10 reserved, 22 budget rejected, and 10¢ held in every applicable scope. | 32 submitted reservation calls on a 12-worker thread pool against a shared tenant and application in SQLite. This establishes the invariant for that fixture. |
| **3,594–4,376 logical requests/s** | [Raw benchmark data](../results/benchmark.json), [summary](../results/benchmark.md), and [measurement code](../finops/report.py). At 100,000 requests, minimum `3594.028` and maximum `4375.707` across six runs. Throughput is count divided by replay elapsed seconds. | Recorded Apple M4 local synthetic runs, two repeats per strategy. Includes workload generation and replay. The figure excludes reporting, HTTP and live model calls. Restrict the range to the 100,000-request workload. |
| **0.492–0.625 ms local gateway p99** | [Raw benchmark data](../results/benchmark.json) and [aggregation](../scripts/benchmark.py#L64). At 100,000 requests, the lowest and highest strategy medians of the two run-level p99 values were `0.492313` and `0.6247085` ms. | This is a range of strategy summaries, with routing through SQLite settlement included. Workload generation, HTTP, reporting and remote inference sit outside the gateway measurement. |
| **30 automated tests passed** | [Pytest suite](../tests/test_lab.py) and [GitHub main CI](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/48714964741). Fresh local `python -m pytest -q` yielded 30 passed in 4.13 s, with one upstream TestClient deprecation warning. | 30 pytest cases. Public Playwright and scanner results come from separate checks. |

## Routing comparison and limits

The replay uses the same generated requests, thresholds, pricing, seed, and budget configuration for each strategy, with isolated ledgers. Attempts reaching the same request, model, and attempt index share their seeded quality and failure draws. A completed attempt must meet the observed quality threshold to pass. Each strategy stops at its first passing attempt. A failed attempt or a completion below threshold can consume the remaining plan.

| Strategy | Quality and latency before execution | Retries, fallbacks, and budget |
| --- | --- | --- |
| Fixed premium | Always selects premium. Method applies observed quality when scoring outcomes. The configured latency limit does not restrict routing. | Up to two premium attempts, with no model switch. Reserves the full two-attempt quote or budget-rejects the request. |
| Cheapest eligible | Picks the lowest quoted cost among models whose **first** attempt fits the latency setting. Uses observed quality after execution. No eligible initial model means policy rejection. | Up to three attempts, with the same model first and on retry, followed by premium. Recovery may exceed the configured latency setting. Reserves the full three-attempt quote or budget-rejects. |
| Quality-aware | Filters by expected quality and individual simulated latency. Checks both attempts against expected quality and their summed latency against the limit. Observed quality can still fall below threshold. | Up to two attempts. Considers premium recovery first, then a same-model repeat. Can select a single affordable attempt when a recovery plan cannot fit for a candidate. Scores candidates by estimated cost with a recovery penalty. If quality and latency fit but no candidate is affordable, it budget-rejects. Otherwise, absence of an eligible candidate is a policy rejection. |

All admitted plans reserve their full quoted attempt costs atomically against available tenant and application limits across daily and monthly windows. They settle actual attempt costs and release unused holds. Shared allocation is accounted for separately. Identical submitted demand makes this a useful comparison of policy trade-offs. Different admission rules, latency scopes, and maximum recovery costs prevent an equal-constraint ranking. Simulated model p50 sums attempt latencies per executed request and excludes rejected requests. [Gateway](../finops/gateway.py) · [Ledger](../finops/ledger.py) · [Report aggregation](../finops/report.py)

## Claims that should not be published

- Production savings, a universal routing advantage, or equal service levels inferred from the 62.6% or 55.1% default replay.
- Equal end-to-end latency enforcement across strategies, or attainment of the 800 ms setting by cheapest eligible or fixed premium in the complex replay.
- A zero-cost successful outcome in the restrictive case, or zero passing outcomes across all three strategies.
- Production throughput, a public HTTP latency target of 0.625 ms, or a claim that all tested workloads achieved 3,594–4,376 requests/s.

## Screenshots and CI

- [Executive dashboard](screenshots/fact-check/executive-dashboard.png) — default quality-aware strategy with fixed premium as the selected baseline.
- [Routing strategy comparison](screenshots/fact-check/routing-comparison.png) — default replay side by side.
- [Budget enforcement and cost attribution](screenshots/fact-check/budget-and-attribution.png) — live replay with the 1¢ application cap. This illustrates rejection and attribution separately from the 1,000-request recorded budget experiment.

GitHub's latest completed main-branch Project 09 workflow at fact-check time was [run 48714964741](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/48714964741). It passed regression tests, source and dependency audits, secret and container scans, and configured public smoke. Weekly scans remain configured on main for Wednesday at 04:23 UTC (09:53 IST). The workflow history returned no scheduled run at verification time. [Workflow configuration](../../../.github/workflows/project09.yml)

## Five engineering takeaways

1. Report spend per passing logical request with the pass rate and rejection counts to make the business outcome visible.
2. Reserve for the complete planned attempt chain and settle against incurred spend, returning unused holds.
3. Compare routing under the same admission rules and end-to-end latency limits before drawing an equal-service cost conclusion.
4. Show policy rejections separately from budget denials and render cost per pass as undefined when no outcome passes.
5. Label synthetic local gateway measurements separately from public browser response time and model inference estimates.
