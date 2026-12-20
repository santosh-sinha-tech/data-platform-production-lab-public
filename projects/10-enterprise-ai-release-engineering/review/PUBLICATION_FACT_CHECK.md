# Publication fact check · Verified implementation with disclosed limitations
The only proposed numerical claims are the synthetic comparisons below. Reproduce with engine.py run, seed 42, evaluator and dataset v1, holdout, policy v1, parent 111. Raw counts in results/evaluation-comparison.md use identical cases within each pair.

|Claim|Inputs and calculation|Qualification|
|---|---|---|
|A gains 4.4 percentage points|211 vs 111, (472−450)/500 × 100|Finance loses 10 points, (80−90)/100 × 100|
|B gains 8 points at higher expense|311 vs 111, (490−450)/500 × 100. Cost (3−2)/2 = 50% and simulated latency (155−100)/100 = 55%|Blocked despite gains|
|C and D each gain 8 points|121 and 222 vs 111, (490−450)/500 × 100 each|Offline results only. C subsequently rolled back and D promoted.|
|E ties|222 vs 111, 75/75 each|Inadequate samples|
|F gains 2.8 points|112 vs 111, (464−450)/500 × 100|Invalid objects and citation losses|

## Experiment C canary reconciliation

The [deployed engine](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/blob/9e96d9ea16e5f64284b420ce4251ab36b8ff02fa/projects/10-enterprise-ai-release-engineering/engine.py) defines the thresholds in `POLICY` and computes the replay in `run`. The [public C report](https://elevatemantra-ai-release-lab.onrender.com/case/C) records a 25% routing target for profile 121. Deterministic assignment exposed 235 of 1,000 simulated requests (23.5%). The prior 5% stage is included in that cohort.

|Metric|Calculation|Meaning|
|---|---|---|
|Failure rate|136 / 235 × 100 = **57.9%**|All 136 exposed finance requests fail under the scripted shift. Within finance alone the failure rate is 136/136.|
|Success rate|99 / 235 × 100 = **42.1%**|The other 99 exposed requests pass. The dashboard displays this value as pass rate.|

Rollback compares unrounded success (`1 − 136/235`) with the 90% minimum. It also checks whether simulated latency exceeds 130 ms. Either breach suffices. Both occurred at 170 ms and 42.1% success, restoring baseline 111. The 98% offline pass rate uses a separate 500-case holdout. These are synthetic replay outcomes, unsuitable for claims about real customers or production incident rates.

## Publication scope

Suitable only as scripted demonstrations after release checks. Policies differ in segment constraints. One different verdict cannot establish superiority. Exclude real savings, production capacity, statistical generalization and semantic safety claims. Local benchmark rows in results/benchmark.md are engineering diagnostics only. Throughput divides pairs by timed scoring seconds. No raw timer series retained. The repository workflow schedules Wednesday checks at 04:38 UTC. Initial run 50608609176 passed scans but failed the startup probe. Check the [latest workflow](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/workflows/project10.yml) for the replacement run.

[Push verification](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50608835135) and [PR verification](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50608852571) both passed at dddf12910349de996432f270957a51d03dd899c1 after bounded readiness retries. The workflow defines Wednesday scans. A scheduled execution has not yet been observed. See the [live review](LIVE_VALIDATION_RESULTS.md) for the verified main-branch run.

The single 752 ms observation in LIVE_VALIDATION_RESULTS.md is one browser navigation, unsuitable as a service performance claim. Review ratings are subjective. Architecture sizing is hypothetical. Benchmark rates in results/benchmark.md cannot be independently recomputed from rounded output alone and are excluded from promotional claims.
