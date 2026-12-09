# Deployment validation

## Public target

A working Project 09 public URL has not been verified. The candidate Render hostname's health check returned HTTP 404 on December 9, 2026. Public HTTPS, real ingress behavior, idle startup, deployed browser performance and public screenshots remain pending. The Render connector or an authenticated hosting route and free workspace capacity are needed. No prior deployment was changed.

## Local release candidate

Chrome 158.0.8127.108 ran Playwright against the Linux AMD64 container over loopback. The container ran as UID 10001 with a read-only root, tmpfs, dropped capabilities, no-new-privileges, and bounded CPU, memory and PIDs. Health returned HTTP 200. CSP frame denial, no-store headers, keyboard skip-to-content, ten injected scenarios, two reversed response deliveries, layout checks, and browser console checks passed. Desktop was 1440 × 900, tablet 768 × 1024 and mobile 390 × 844. The first local dashboard replay was approximately 585 ms and ten warm scenario replays took approximately 185–350 ms. Those timings include local browser and HTTP processing. A Render cold start was not observed.

The GitHub repository URL and existing ElevateMantra website both returned HTTPS GET 200. The website returned 404 to HEAD, so the verification used the same GET method a browser navigation uses. [GitHub](https://github.com/santosh-sinha-tech/data-platform-production-lab-public) · [ElevateMantra](https://www.elevatemantra.com/)

- [Machine-readable local browser report](browser-local.json)
- [Eleven local screenshots](screenshots/README.md)
- [Initial and final local scorecard](REVIEW_SCORECARD.md)
