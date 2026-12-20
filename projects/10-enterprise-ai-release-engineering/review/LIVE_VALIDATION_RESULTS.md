# Public validation · 2026-12-20 UTC
[Render deployment](https://elevatemantra-ai-release-lab.onrender.com/) at 9e96d9ea16e5f64284b420ce4251ab36b8ff02fa. HTTPS GET /health returned HTTP/2 200 and ready true with CSP, HSTS and nosniff. Chromium returned 200 for the page. One navigation duration was 752 ms, including document load but excluding subsequent asynchronous results. No latency guarantee.

Playwright smoke.py passed at 1280, 768 and 375 pixels. Tested document width, keyboard input, stale D arriving after C, four replay steps and rollback, with no page exceptions. Captured screenshots at 1360 and 390 pixels. No other browser engines tested. Free service may sleep.

Second live pass confirmed all six decisions and D promotion. Native select type-ahead followed by Enter changed A to B. ArrowDown alone did not confirm a change in this browser.

## Final evidence review · 2026-12-20 UTC

Render reported deployment `dep-dcjq48s0916s73bn2fj0` live at [9e96d9ea16e5f64284b420ce4251ab36b8ff02fa](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/commit/9e96d9ea16e5f64284b420ce4251ab36b8ff02fa). Its [initial workflow](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50608609176) failed at the startup probe. The [successful main workflow](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/50609224397) tested `41552f85af22cce2359f3ef1a5b199cdbed281dd`, including regression, Bandit, pip-audit, Gitleaks, Trivy and container browser checks.

The [comparison through pre-review main](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/compare/9e96d9ea16e5f64284b420ce4251ab36b8ff02fa...fa2d79e69f6be95149a9e0a49924f01929c5b974) shows documentation, screenshots, repository instructions and one CI change. The readiness probe retries transient errors with time limits. Runtime code, static assets, build inputs, dependencies and security gates are unchanged. No redeployment was needed. This verifies matching source inputs and observed behavior. CI scanned a separately built image and cannot attest to the running image digest.

The first health request did not parse as JSON. Its status and cause were not captured. Chromium then returned HTTPS 200 for [health](https://elevatemantra-ai-release-lab.onrender.com/health) with `{"ready":true}`, CSP restricting default sources to self and framing to none, HSTS max-age 31536000 and nosniff. The homepage returned 200. This spot check cannot establish availability over time.

All six public JSON reports matched local engine output after excluding the variable processing time. Chromium confirmed the displayed decisions and advanced both approved replays.

|Scenario|Aggregate|Segment-aware|Replay|
|---|---|---|---|
|A|PASS|BLOCK|Withheld|
|B|BLOCK|BLOCK|Withheld|
|C|PASS|PASS|Shadow → 5% → 25% → ROLLED_BACK to 111|
|D|PASS|PASS|Shadow → 5% → 25% → 50% → PROMOTED|
|E|INSUFFICIENT_EVIDENCE|INSUFFICIENT_EVIDENCE|Withheld|
|F|BLOCK|BLOCK|Withheld|

At C’s 25% target, 136/235 failed (57.9%) and 99/235 passed (42.1%). Success fell below 90% and simulated latency exceeded 130 ms at 170 ms. Either violation triggers rollback. See the [calculation and scope](PUBLICATION_FACT_CHECK.md#experiment-c-canary-reconciliation).

Public smoke checks passed again at 1280, 768 and 375 pixels. All 13 local pytest cases passed, including origin, request size and promotion restrictions. Public traffic is a read-only replay. The checks cover synthetic behavior and selected controls only.
