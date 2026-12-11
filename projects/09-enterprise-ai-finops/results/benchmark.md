# Local benchmarks

Measured on Apple M4 (arm64), macOS 26.7.3, Python 3.13.3. Seed 42.
Each sample uses a fresh process and a 100-request warmup. Runs use replayed duplicate events and ample budgets.
Gateway p50/p95/p99 measure request generation excluded, routing through SQLite settlement included. Throughput measures the replay loop with workload generation. Aggregation and HTTP transport are outside both measures.
Peak RSS is the highest process high-water mark across repeats, including report generation. Model p50 is separate and simulated.
The run used normal workstation scheduling and no controlled thermal or I/O isolation.

| Requests | Strategy | Repeats | Requests/s min–max | Gateway p50 / p95 / p99, ms | Peak RSS MiB |
| ---: | --- | ---: | ---: | --- | ---: |
| 1,000 | premium | 2 | 4,070–4,227 | 0.211 / 0.320 / 0.479 | 34.7 |
| 1,000 | cheapest | 2 | 3,149–3,754 | 0.256 / 0.454 / 0.687 | 35.1 |
| 1,000 | quality-aware | 2 | 3,308–3,887 | 0.231 / 0.466 / 0.645 | 34.8 |
| 10,000 | premium | 2 | 4,234–4,378 | 0.210 / 0.295 / 0.501 | 40.3 |
| 10,000 | cheapest | 2 | 3,631–3,912 | 0.243 / 0.358 / 0.582 | 42.9 |
| 10,000 | quality-aware | 2 | 3,499–4,096 | 0.221 / 0.318 / 0.633 | 40.4 |
| 100,000 | premium | 2 | 4,128–4,376 | 0.211 / 0.277 / 0.540 | 37.1 |
| 100,000 | cheapest | 2 | 3,594–3,720 | 0.242 / 0.327 / 0.625 | 37.3 |
| 100,000 | quality-aware | 2 | 4,219–4,247 | 0.218 / 0.263 / 0.492 | 39.6 |

## Simulation economics and invariants

Monetary results are identical across repeats at each size and strategy. The raw record contains both runs.

| Requests | Strategy | Total USD | Cost/pass USD | Quality pass | Retry USD | Fallback USD | Sim. p50 ms | Budget rejects | Deduplicated | Accounting |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1,000 | premium | $3.965250 | $0.003969 | 99.90% | $0.077833 | $0.000000 | 960 | 0 | 334 | balanced |
| 1,000 | cheapest | $3.467434 | $0.003488 | 99.40% | $3.053911 | $2.759058 | 640 | 0 | 334 | balanced |
| 1,000 | quality-aware | $1.318743 | $0.001597 | 82.60% | $0.313981 | $0.313981 | 1220 | 0 | 334 | balanced |
| 10,000 | premium | $39.602890 | $0.003961 | 99.97% | $0.735441 | $0.000000 | 960 | 0 | 3,334 | balanced |
| 10,000 | cheapest | $34.798429 | $0.003510 | 99.13% | $30.759083 | $27.810163 | 640 | 0 | 3,334 | balanced |
| 10,000 | quality-aware | $13.103025 | $0.001581 | 82.86% | $3.105669 | $3.105669 | 1220 | 0 | 3,334 | balanced |
| 100,000 | premium | $400.211489 | $0.004004 | 99.96% | $7.803112 | $0.000000 | 960 | 0 | 33,334 | balanced |
| 100,000 | cheapest | $353.837307 | $0.003569 | 99.13% | $313.267576 | $283.280020 | 640 | 0 | 33,334 | balanced |
| 100,000 | quality-aware | $132.803251 | $0.001612 | 82.38% | $31.496513 | $31.496513 | 1220 | 0 | 33,334 | balanced |

See the [raw samples](benchmark.json) and [runner](../scripts/benchmark.py). The [routing report](routing-comparison.md) records a separate constrained-budget run. The concurrency test directly exercises shared reservations with 32 contenders.
