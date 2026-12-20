# Local paired benchmark
 Darwin 25.6.0 arm64 3.15.2

D / seed 42. Warmup 500. Three sequential trials per size. Pair loop includes timer and list overhead. Percentiles use sorted microseconds at floor(n × q). RSS is cumulative process high water in bytes on macOS. Hash checks serialized content. Decision includes repeated integrity check. Write includes JSON and SQLite disk commit. No model inference.

|Pairs|Pairs/s|p50 µs|p95|p99|RSS|Hash ms|Decision ms|Write ms|
|---|---|---|---|---|---|---|---|---|
| 1000 | 321341 | 1.71 | 7.04 | 9.08 | 27770880 | 1.8 | 2.88 | 2.11 |
| 1000 | 337211 | 1.67 | 6.92 | 7.71 | 27803648 | 1.94 | 2.67 | 1.97 |
| 1000 | 325358 | 1.71 | 7.0 | 8.29 | 27836416 | 1.77 | 2.72 | 2.0 |
| 10000 | 302049 | 1.75 | 7.04 | 9.25 | 49823744 | 18.93 | 26.99 | 12.91 |
| 10000 | 299215 | 1.75 | 7.08 | 11.42 | 56393728 | 18.15 | 27.87 | 11.1 |
| 10000 | 323308 | 1.71 | 7.0 | 7.5 | 62881792 | 18.94 | 27.27 | 11.2 |
| 100000 | 312144 | 1.75 | 7.0 | 8.42 | 270057472 | 183.21 | 297.03 | 111.41 |
| 100000 | 310143 | 1.71 | 7.0 | 8.54 | 326434816 | 180.39 | 306.14 | 115.63 |
| 100000 | 337884 | 1.71 | 6.88 | 8.29 | 337346560 | 180.56 | 295.61 | 103.52 |
