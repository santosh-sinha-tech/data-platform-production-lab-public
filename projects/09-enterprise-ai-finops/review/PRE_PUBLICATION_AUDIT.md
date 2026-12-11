# Pre-publication audit

Review date: December 9, 2026. Engineering self-review from six roles. The initial browser run targeted the local Python server. The follow-up targeted the restricted Linux AMD64 container. The public follow-up ran on December 11, 2026 IST against the deployed Render origin.

| Severity | Finding and impact | Remediation or disposition |
| --- | --- | --- |
| P0 | Verified public HTTPS deployment and target-specific audit were pending. | Closed. The Free service is live. HTTPS, health, headers, browser audit and screenshot capture passed. |
| P1 | Chrome requested a missing favicon and emitted an HTTP 404 console error on first load. | Added an explicit same-origin branded icon. Rebuilt and reran the browser audit with zero browser errors. |
| P1 | Lowest spend can hide a severe reduction in accepted or passing outcomes. | Dashboard and measured comparison show passing counts, quality rates, cost per pass, and both rejection classes alongside spend. A no-route fixture reports undefined cost per outcome. |
| P1 | A delayed scenario could make the dashboard show outdated input results if responses were rendered on arrival. | Added a monotonic UI request generation guard and a browser test that delivers seed 123 after seed 124. The latest result stayed visible. |
| P2 | A shared reverse proxy can pool source IPs into one limiter bucket. | Validate the free-tier ingress topology and expected traffic during live review. Scale rate limiting with verified proxy trust and shared state when needed. |

Initial browser passes included all ten scenario controls and mobile/tablet layouts before the console assertion flagged the favicon. The final local run exercised the desktop, tablet and mobile layouts, keyboard skip navigation, routing and baseline selectors, attribution filters, advanced pricing and budget controls, reset and preset, and the stale-response guard. It captured eleven dashboard views. See the [scorecard](REVIEW_SCORECARD.md) and [browser evidence](browser-local.json).

The same browser suite passed over live HTTPS. Warm browser replays exceeded the illustrative two-second target, with 3.72–3.91 seconds end to end from the test client. Render idle wake-up was not measured. The free-tier latency limitation is disclosed in the [live evidence](LIVE_VALIDATION_RESULTS.md).
