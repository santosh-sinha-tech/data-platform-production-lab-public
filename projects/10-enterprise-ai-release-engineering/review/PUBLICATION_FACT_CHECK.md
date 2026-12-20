# Publication fact check · Verified implementation with disclosed limitations
The only proposed numerical claims are the synthetic comparisons below. Reproduce with engine.py run, seed 42, evaluator and dataset v1, holdout, policy v1, parent 111. Raw counts in results/evaluation-comparison.md use identical cases within each pair.

|Claim|Inputs and calculation|Qualification|
|---|---|---|
|A gains 4.4 percentage points|211 vs 111, (472−450)/500 × 100|Finance loses 10 points, (80−90)/100 × 100|
|B gains 8 points at higher expense|311 vs 111, (490−450)/500 × 100. Cost (3−2)/2 = 50% and simulated latency (155−100)/100 = 55%|Blocked despite gains|
|C and D each gain 8 points|121 and 222 vs 111, (490−450)/500 × 100 each|C fails online simulation with (235−136)/235 = 42.13% at 25% target. See results/rollout-simulation.md|
|E ties|222 vs 111, 75/75 each|Inadequate samples|
|F gains 2.8 points|112 vs 111, (464−450)/500 × 100|Invalid objects and citation losses|

Suitable only as scripted demonstrations after release checks. Policies differ in segment constraints. One different verdict cannot establish superiority. Exclude real savings, production capacity, statistical generalization and semantic safety claims. Local benchmark rows in results/benchmark.md are engineering diagnostics only. Throughput divides pairs by timed scoring seconds. No raw timer series retained. Weekly Wednesday 04:38 UTC workflow configured locally. Initial run 50608609176 passed scans but failed the startup probe. Check the [latest workflow](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/workflows/project10.yml) for the replacement run.

[Push verification](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50608835135) and [PR verification](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50608852571) both passed at dddf12910349de996432f270957a51d03dd899c1 after bounded readiness retries. The workflow defines Wednesday scans. A scheduled execution has not yet been observed. This evidence-only update is subject to fresh checks.

The single 752 ms observation in LIVE_VALIDATION_RESULTS.md is one browser navigation, unsuitable as a service performance claim. Review ratings are subjective. Architecture sizing is hypothetical. Benchmark rates in results/benchmark.md cannot be independently recomputed from rounded output alone and are excluded from promotional claims.
