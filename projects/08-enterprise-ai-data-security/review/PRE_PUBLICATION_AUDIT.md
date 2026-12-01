# Project 08 pre-publication audit

## Scope and decision

The live application is an engineering demonstration of disclosure decisions at retrieval, model and user boundaries. It builds confidence in ElevateMantra's security-aware delivery and architecture advisory through visible policies, failure evidence and reproducible measurements. The demonstration uses controlled synthetic fixtures and explicitly simulated identities, connectors and model responses.

See the [scorecard](REVIEW_SCORECARD.md), [live verification](LIVE_VALIDATION_RESULTS.md) and [security release record](../../../docs/security-audits/08-enterprise-ai-data-security.md).

| Priority | Finding and evidence | Impact | Correction and effort | Acceptance check |
|---|---|---|---|---|
| P0 | Refreshed Trivy DB identified CVE-2026-124709 in cached Alpine libcrypto3 and libssl3, both at 3.5.9-r1. Each package also had one low finding for CVE-2026-107493. | Release build contained known high-severity package findings. | Require both packages at 3.5.9-r2 or later and rebuild. About 30 minutes plus CI and hosting. | Patched AMD64 scan passes, with patched packages present in Render build evidence. |
| P1 | Threat model link depended on GitHub. The initial audit observed transient 429 for that path, and reviewer previously reported click-through failure. | Reviewers can miss limitations at the point of use. | Serve the canonical public Markdown at a fixed same-origin plain-text route and keep the source link. About 30 minutes. | Clicking the in-app link opens the content, and the endpoint passes the content type and header checks. |
| P1 | The original introduction omitted explicit simulated identity language and a suggested first task. Benchmark context was confined to related documentation. | Visitors may infer real deployment identity, model integration or production timing. | Add the business distinction, guided first run and benchmark scope beside the evidence. About 30 minutes. | Text visible in desktop and mobile captures. |
| P1 | The run button was available before the catalog loaded. Overlapping runs could finish in reverse order. Three failure buttons rely on isolated evidence. | Empty selection, stale result or misleading attribution to a live run. | Disable submit until options load, discard stale results and label isolated evidence. About 30 minutes. | Live first-use and fixture run pass, including the isolated-case label. |
| P1 | GitHub README visually emphasized the loopback link before the public URL. | External reviewers could follow a link that requires a local server. | Place the public link and cold-start note first and explain loopback explicitly. About 10 minutes. | Public README and both local and hosted instructions resolve to their intended destinations. |
| P2 | Cold start and external GitHub throttling can delay a first review. | Public review experience is variable. | Keep the free-tier warning and consider hosting or content alternatives if traffic changes. About half a day to test. | Report reproducible timings and link results. |
| P2 | Hosted private registry artifact is unavailable to the independent scanner. | Build recipe and package logs give stronger evidence than source alone, with no byte-for-byte attestation. | Use an independently retrievable, digest-pinned image and attest provenance if hosting supports it. One to two days. | Hosted runtime digest matches the CI attestation and scanned artifact. |
| P2 | Fixed synthetic templates, in-process counters, whole-output buffering and fixture identities bound generalization. | Enterprise production capacity and IAM assurance remain open. | Add held-out corpora and a separate production-like integration and observability test. Several days. | Independently review tested data diversity, auth claims, stage latency and exported telemetry. |
| P2 | Responsive and keyboard controls were inspected in Chrome, with no participant panel or assistive technology study. | Some accessibility and usability problems may remain. | Run a participant walkthrough, a screen-reader pass and physical-device checks. One day. | Document observed task completion, keyboard focus and mobile behavior. |

## Technical claim reconciliation

- The detector uses normalized deterministic patterns and rule weights rather than a learned classifier. Published precision, recall and F1 refer to labeled synthetic records across repeated template mixes.
- The simulator produces deterministic responses and split chunks. A buffered validation demonstration does not benchmark provider streaming latency.
- The vault uses Fernet and a request-local SQLite store. Authorized recovery is a unit-tested internal contract. The public API exercises rejection, and exposes no token resolution or administrative mutation endpoint.
- Protective mode held or transformed all eight cases in the defined disclosure corpus. The deliberately missed identifier and false positive make generic leakage or compliance claims unsupported.
- Browser timing includes the public path. The measured p95s in the benchmark are in-process. The sizing illustrations in the architecture are assumptions.
- The demo publicly serves only prepared fixture data and aggregate counts. Production requires authenticated identities, governed connectors, centralized auditing and a separately reviewed deployment.

## Disposition

**APPROVED WITH DISCLOSED LIMITATIONS** for promotion as a synthetic engineering demonstration. The OpenSSL blocker was remediated and the hosted build confirmed both patched package versions. All four practical P1 changes shipped and were verified on the public release. Unresolved P2 limits include variable free-tier wake time, intermittent external document throttling, hosted image provenance, limited synthetic benchmark diversity and no independent user or assistive-technology study.

The weekly Project 08 GitHub Actions schedule remains defined on the default branch at 05:37 UTC Tuesdays. The workflow runs tests, Bandit, pip-audit, Gitleaks, Trivy and smoke checks. Deployment remains manual. No paid service or project outside Project 08 was changed.
