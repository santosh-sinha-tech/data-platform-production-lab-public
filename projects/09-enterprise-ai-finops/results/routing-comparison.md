# Routing comparison

Seed 42. Dollar values use synthetic rates and include shared spend. Quality pass is measured per submitted logical request.

## Default scenario

| Strategy | Spend | Passing | Cost per pass | Budget rejected | Policy rejected | Model p50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| premium | $0.492005 | 120/120 (100.0%) | $0.004100 | 0 | 0 | 960 |
| cheapest | $0.456051 | 120/120 (100.0%) | $0.003800 | 0 | 0 | 640 |
| quality-aware | $0.184018 | 100/120 (83.3%) | $0.001840 | 0 | 0 | 1220 |

## Complex workload with tight latency

| Strategy | Spend | Passing | Cost per pass | Budget rejected | Policy rejected | Model p50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| premium | $0.841264 | 120/120 (100.0%) | $0.007011 | 0 | 0 | 1920 |
| cheapest | $0.998821 | 119/120 (99.2%) | $0.008393 | 0 | 0 | 3200 |
| quality-aware | $0.010000 | 0/120 (0.0%) | undefined | 0 | 120 | undefined |

## Budget pressure across a month boundary

| Strategy | Spend | Passing | Cost per pass | Budget rejected | Policy rejected | Model p50 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| premium | $0.853121 | 250/1000 (25.0%) | $0.003412 | 750 | 0 | 960 |
| cheapest | $0.846451 | 313/1000 (31.3%) | $0.002704 | 687 | 0 | 320 |
| quality-aware | $0.645235 | 402/1000 (40.2%) | $0.001605 | 504 | 0 | 1220 |

The complex, tight-latency case can prevent Strategy C from finding an eligible model.
A lower total bill in that case can accompany zero quality-passing outcomes. The same input requests were offered to each strategy.
Fixed premium always sends to premium. Cheapest eligible applies the latency constraint to its initial model only.
