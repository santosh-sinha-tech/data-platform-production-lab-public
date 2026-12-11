# Deployment validation

## Public target

On December 11, 2026 IST, Render reported the Oregon Free deployment live for source commit `a93c2d3fc35e10fd7013af6c5136609d7f6707bd`. Deployment took 38.8 seconds from build start to live. It is a separate web service with automatic deploys disabled. [Public application](https://elevatemantra-ai-finops.onrender.com/) · [Render deploy](https://dashboard.render.com/web/srv-dcdnqttbedkc739rnls0/deploys/dep-dcdnqu5bedkc739rnmu0)

- Public `/health` returned HTTP 200 and `{"status":"ok"}`. The homepage returned HTTP/2 200 with a valid certificate, CSP, frame denial, HSTS, no-store, restrictive permissions policy and nosniff.
- Chrome 158 completed the public Playwright suite at 1440 × 900, 768 × 1024 and 390 × 844. Keyboard navigation, all ten visible injections, stale-response protection and console checks passed. GitHub and ElevateMantra both returned HTTP 200.
- First browser result after the health probe took 6.69 seconds. Ten subsequent UI replays took 3.72–3.91 seconds end to end, including remote network, render and service time. The service was freshly deployed. These are not measurements of wake-up after idle or of local gateway performance.
- Render uses its default platform health probe. The public application endpoint is checked independently. Free hours are shared with other free services, and remaining monthly hours could not be established through the available service metrics. No paid resources were provisioned.

[Public browser report](browser-public.json) · [Eleven public and eleven local screenshots](screenshots/README.md)

## Local release candidate

Chrome 158.0.8127.108 ran Playwright against the Linux AMD64 container over loopback. The container ran as UID 10001 with a read-only root, tmpfs, dropped capabilities, no-new-privileges, and bounded CPU, memory and PIDs. Health returned HTTP 200. CSP frame denial, no-store headers, keyboard skip-to-content, ten injected scenarios, two reversed response deliveries, layout checks, and browser console checks passed. Desktop was 1440 × 900, tablet 768 × 1024 and mobile 390 × 844. The first local dashboard replay was approximately 585 ms and ten warm scenario replays took approximately 185–350 ms. Those timings include local browser and HTTP processing. A Render cold start was not observed.

The GitHub repository URL and existing ElevateMantra website both returned HTTPS GET 200. The website returned 404 to HEAD, so the verification used the same GET method a browser navigation uses. [GitHub](https://github.com/santosh-sinha-tech/data-platform-production-lab-public) · [ElevateMantra](https://www.elevatemantra.com/)

- [Machine-readable local browser report](browser-local.json)
- [Eleven local screenshots](screenshots/README.md)
- [Initial and final local scorecard](REVIEW_SCORECARD.md)
