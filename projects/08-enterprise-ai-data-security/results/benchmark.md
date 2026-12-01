# Measured benchmark

Darwin arm64, Python 3.13.3. Peak process RSS 33,734,656 bytes.

The generator cycles ten labeled templates with a sequential suffix where applicable. Labels are per record. A deliberate spaced-email miss and a benign numeric reference false positive represent bounded detection failures.

Each thread-pool configuration ran 40 warm-ups and 1,000 measured calls. Latency is in-process gateway time. Throughput includes scheduling. Percentiles use nearest rank. CPU is cumulative process CPU time per run. Network, browser, deployment and real model time are excluded.

| Records | Precision | Recall | F1 | FPR | FNR |
|---:|---:|---:|---:|---:|---:|
| 100 | 0.833 | 0.833 | 0.833 | 0.250 | 0.167 |
| 1000 | 0.833 | 0.833 | 0.833 | 0.250 | 0.167 |
| 10000 | 0.833 | 0.833 | 0.833 | 0.250 | 0.167 |

| Workers | Security | Mean ms | P50 ms | P95 ms | P99 ms | Requests/s |
|---:|---|---:|---:|---:|---:|---:|
| 1 | False | 0.072 | 0.062 | 0.117 | 0.199 | 12292.909 |
| 1 | True | 0.162 | 0.153 | 0.268 | 0.398 | 5760.490 |
| 4 | False | 0.594 | 0.542 | 0.928 | 1.156 | 6461.952 |
| 4 | True | 0.687 | 0.674 | 1.043 | 1.329 | 5632.118 |
| 8 | False | 1.611 | 1.608 | 2.050 | 2.255 | 4846.542 |
| 8 | True | 1.749 | 1.722 | 2.833 | 3.656 | 4471.487 |

Disclosure corpus of 8 cases produced 8 baseline leaks. The secured run detected 8 and prevented 8 across model input and authorized output.

The JSON includes stage timings and CPU measurements. Repeated templates, one host and an echo-model simulator limit generalization.

Benchmark host hardware was Apple M4, 10 logical CPUs and 16 GiB RAM.
