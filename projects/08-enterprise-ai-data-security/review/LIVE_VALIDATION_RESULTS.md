# Live validation and reproducibility

Observed December 1, 2026 in Chrome via Playwright, against the unauthenticated [public demo](https://elevatemantra-ai-data-security.onrender.com/). Request timings are single-client observations from this audit, with no load test.

## Initial browser findings

| Navigation | HTTP on first response | Response start | Playground ready |
|---|---:|---:|---:|
| First, after inactivity | 503 | 326 ms | 19,800 ms |
| Warm 1 | 200 | 283 ms | 920 ms |
| Warm 2 | 200 | 281 ms | 901 ms |
| Warm 3 | 200 | 281 ms | 905 ms |

Playground ready means that the scenario catalog and failure controls had rendered. The first request received a Render startup page and the browser subsequently reached the app. Idle duration was not instrumented. The initial browser logged the 503, two aborted root navigations, a 404 console message without a location in the initial capture, and a root 405. No JavaScript exception was logged. At 1440, 768 and 390 CSS pixels the document scroll width matched the viewport. At 390 px the benchmark scroll area was 480 px wide internally. First-use clarity was reviewed by inspection, without timed participant testing.

Browser link probes returned 200 for the GitHub project and ElevateMantra. GitHub's architecture and benchmark blob pages returned 503 and its threat model returned 429 during this browser batch. Direct public checks had previously returned 200 for the threat model. The release adds a first-party route for that document.

## Functional and security checks

The browser activated all 18 failure-lab buttons. Fifteen issued successful public scenario requests, including the expected blocked policy outcomes. Administrative access, rate limit and input size buttons display isolated evidence. Authorized token recovery and high-rate rejection were checked in the isolated regression suite. The public playground intentionally exposes no reviewer identity and no re-identification endpoint.

Additional bounded calls verified model-boundary tokenization for analyst/support, redaction for analyst/analytics and under strict policy, response masking for an analyst, tenant denial with the disclosure baseline selected, and denial of token resolution. Six scenario API round trips took 280–323 ms on the initial warm deployment. The admin mutation and OpenAPI URLs returned 404. Invalid and over-budget JSON returned sanitized 422 and 413 responses respectively. A request with a foreign Origin received no CORS permission. Audit logs were checked locally through regression assertions and source review. Production log retention and redaction are outside this fixture scope.

The live health endpoint returned HTTP 200 with an OK body. HTTPS verification observed HSTS, restrictive CSP with frame denial, nosniff, no-referrer, and no-store. Live probes excluded load and exhaustion exercises.

## Local benchmark reproduction

The original [published baseline](../results/benchmark.md) is retained. A separate [December 1 reproduction](benchmark-reproduction.json) used the existing script, a temporary output directory, Darwin ARM64 and Python 3.13.3. Each configured worker/check combination uses 40 warmup calls and 1,000 measured calls. P95 is the nearest-rank percentile of in-process timings.

| Check | Published | Reproduced |
|---|---:|---:|
| Precision / recall / F1 | 83.3% each | 83.3% each |
| False-positive / false-negative rate | 25.0% / 16.7% | 25.0% / 16.7% |
| Baseline disclosures / protected prevention | 8 / 8 | 8 / 8 |
| One-worker baseline p50 / p95 | 0.062 / 0.117 ms | 0.067 / 0.148 ms |
| One-worker protected p50 / p95 | 0.153 / 0.268 ms | 0.163 / 0.340 ms |

The reproduced p95 values were about 27% higher. The run did not control host scheduling and does not establish a performance regression. Classifier measurements and policy simulations use repeated synthetic templates and omit network, model, and storage-service timing.

## Final deployment

Render deployed source commit `0b3ad3210d860f38a2a65b9c3063efefb3c00d16`. It reported deployment success at 19:35 IST. Render build logs show libcrypto3 and libssl3 both upgraded to 3.5.9-r2. The Dockerfile requires this version or later. The locally scanned AMD64 image had zero findings after the patch. Render builds its own image and does not make the artifact available to this independent scanner, so the evidence establishes the source commit and package log, plus public runtime behavior, without image byte equivalence.

The final hosted smoke suite passed. The deployed threat model matched the repository document byte for byte. The six bounded scenario probes returned 200 and took 274–315 ms. Unauthorized admin and OpenAPI requests returned 404. Invalid and oversized JSON returned 422 and 413 with sanitized errors. The foreign Origin probe received no CORS permission.

Computed contrast ratios from the configured sRGB colors were 18.06:1 for body text, 15.85:1 for text on cards, 4.80:1 for white on primary blue, and 6.32:1 for links on cards. This was a token-level contrast check, without an accessibility certification claim.

### Final browser measurements

| Navigation | HTTP | Response start | Playground ready |
|---|---:|---:|---:|
| First in fresh Chrome context after rollout verification | 200 | 309 ms | 2,244 ms |
| Warm 1 | 200 | 280 ms | 937 ms |
| Warm 2 | 200 | 278 ms | 901 ms |
| Warm 3 | 200 | 278 ms | 900 ms |

The final first request was taken after rollout verification, so it is not an independent cold start. The final page session recorded zero JavaScript exceptions, console errors, failed browser requests, or HTTP errors. Separate link probes returned 200 for the first-party threat model, GitHub project, architecture and benchmark pages, and ElevateMantra. The GitHub threat model still returned 429 in the request batch. The first-party link opened successfully in Chrome and remains the primary document entry.

All six selectors and all three anchor links were exercised. The three anchors responded to keyboard activation. The browser repeated all 18 failure buttons and verified protected and baseline split-output states. At 1440, 768 and 390 px, page scroll width equaled viewport width. At 390 px, the benchmark table had an internal scroll width of 480 px. Mobile measurements use a simulated viewport instead of a physical device.

[Initial browser observations](browser-initial.json) · [Final browser observations](browser-final.json)

### Screenshot index

Browser captures use a clean unauthenticated context, 1440 × 900 desktop and 390 × 844 mobile viewports. Section images are element crops. Each frame was inspected for unintended personal or browser details. The baseline email uses the reserved example.invalid domain.

- [Desktop landing](screenshots/desktop-landing.png) · [Full desktop page](screenshots/desktop-full.png)
- [Architecture overview](screenshots/architecture.png)
- [Playground before execution](screenshots/playground-before.png) · [Playground after execution](screenshots/playground-after.png)
- [Protection enabled](screenshots/security-enabled.png) · [Synthetic baseline](screenshots/security-baseline.png)
- [Benchmark dashboard](screenshots/benchmark.png) · [Failure injection](screenshots/failure-lab.png)
- [Navigation](screenshots/navigation.png) · [Footer](screenshots/footer.png)
- [Mobile landing](screenshots/mobile-landing.png) · [Mobile playground](screenshots/mobile-playground.png)

A separate browser run delayed the earlier Customer PII response after fetching it from the live service. The more recent cross-tenant denial stayed visible after the earlier response was released.
