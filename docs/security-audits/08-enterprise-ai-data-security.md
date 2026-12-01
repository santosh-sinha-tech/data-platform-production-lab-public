# Security and privacy audit — Project 08

## Scope and release identity

Reviewed 2026-11-30, Asia/Kolkata. Project directory `projects/08-enterprise-ai-data-security/`. Destination `santosh-sinha-tech/data-platform-production-lab-public` was verified public, with default branch `main`. The remote HEAD resolved to `c97b422705964a14d33d08680c60dd60c5e18e24`. Development branch `feat/08-enterprise-ai-data-security` starts at that base. Existing untracked duplicate files in the checkout are excluded from the release candidate.

## Executed checks

| Check | Scope and tool | Outcome |
|---|---|---|
| Unit, integration, API and security regressions | pytest 9.2.0, Python 3.13.3 | 35 passed, zero failed or skipped. Starlette emitted a test-client deprecation warning. |
| Failure scenarios | `PYTHONPATH=. python scripts/failures.py` | All 18 scenario mappings passed. |
| Local browser | Interactive split-output scenario | Unvalidated generated value held, final output redacted, benchmark rendered. The browser stayed at its desktop viewport when a mobile override was requested. |
| Local HTTP deployment smoke | `python scripts/smoke.py` against loopback | Passed on host Uvicorn and the local ARM64 and emulated AMD64 images. The image ran read-only, with bounded CPU, memory and process counts, and without Linux capabilities. |
| SAST | Bandit 1.9.4 over `engine.py app.py scripts` | Zero findings on rerun. Ten low findings in smoke-script assertions were removed by using explicit failure checks. |
| Dependency advisories | pip-audit 2.10.1 against both runtime and test pin files | 25 total pins checked, zero known vulnerabilities, zero skipped. |
| Dependency license review | Inspected installed runtime license metadata | Runtime licenses are MIT, BSD-3-Clause, MIT-0, PSF-2.0, Apache-2.0 and dual Apache-2.0/BSD-3-Clause. Test-only certifi is MPL-2.0 and is neither bundled in the runtime image nor modified. Preserve upstream notices with redistribution. |
| Staged repository tree | Gitleaks 8.30.1, exported Git index, redacted mode | Zero findings on the reviewed snapshot. |
| Existing public base history | Gitleaks 8.30.1, checksum-verified upstream binary, redacted mode, `--log-opts=origin/main` | 19 commits scanned, zero leaks. |

## Findings and remediation

Trivy 0.69.3 (scanner digest `sha256:bcc376de8d77cfe086a917230e818dc9f8528e3c852f7b1aff648949b6258d1c`) scanned the ARM64 Debian candidate `sha256:8c38bd6b4e665503394a8eb1a32a28aedf29f430808448a0316bc1041d9bc121` from a saved image archive. It reported 0 critical, 59 high, 81 medium, 82 low, 15 unknown-severity package findings and 0 image secrets. Counts are package-advisory pairs. High findings comprised 54 operating-system findings and five embedded Python package findings. The Debian candidate was discarded. The replacement uses a digest-pinned Alpine Python base, distribution upgrades at build time and a runtime with pip removed.

The replacement ARM64 image passed the same restricted container smoke suite. Its scanned runtime manifest is `sha256:515694d02adf191ff6c1d694e34bf92563a26c6ef2365c76a90ddb75a14838ad`, shared by the pinned rebuild. Trivy detected Alpine 3.24.4, 29 OS packages and Python package metadata. It reported zero vulnerabilities of all severities and zero image secrets. The scanner warned about third-party SBOM precision and lack of end-of-life metadata for that Alpine version. The AMD64 image `sha256:5e4b9ca15a499f1483040c42593d38ba2e74a77852989f9bcfb70ce2dd2e0f6c` also returned zero vulnerability or secret findings and passed the restricted loopback smoke suite through local emulation. Verify the exact hosted image again before public rollout.

Simulated identities and raw diagnostic inputs are safe only with the committed synthetic fixtures. Detector coverage and the shared quota are bounded. Runtime benchmark output retains hardware and interpreter information. Repository identity, domain-reserved fixture addresses and synthetic test identifiers are intentional public metadata. No production endpoints, private artifacts or runtime logs are included in the project.

## Verdict and publication record

The owner authorized pushing only the audited feature branch before deployment so Render could build from the public Git repository. The first public commit was `efb47460637a3011731c34f4a17865b0e8b840cf`. Gitleaks reported zero findings in its one-commit publication range.

On 2026-12-01 Render built that commit with the project Dockerfile using $0 compute, a `/health` probe, HTTPS security headers, and manual deployment. The [public HTTPS smoke test target](https://elevatemantra-ai-data-security.onrender.com) passed the health, strict-transport, framing, static assets, benchmark and failure evidence checks. Synthetic cases verified tenant isolation, fail-closed behavior, obfuscated identifier redaction, and split-output protection. GitHub Actions [run 46608365261](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/46608365261) passed the project tests, dependency and secret scans, high/critical container vulnerability gate, image secret scan, and local container smoke. The hosted image was built independently by Render from the scanned source and Dockerfile. Its registry digest was unavailable for direct comparison with the locally scanned images.

The navigation follow-up is based on `a3959f65b753fe20075138c4b163fec88a25c73c`. Its scope is the public brand footer, Project 08 links, and repository catalog entry. Both external destinations are intentionally public. The ownership, disclosure, and hosting configuration code was outside the diff. The local suite passed 35 tests, JavaScript syntax validation passed, and Bandit reported no findings.

The palette follow-up began from `c5620f494ef97427e8b111107c4f83e4755647fc`. The demo CSS uses the public ElevateMantra background, primary blue, gold accent, and text colors. This change is limited to the stylesheet.

The independent pre-publication audit began from `1ada5e1c7aa55d3d13d2f84a5f12b51e7af12063`. On December 1, 2026, Trivy 0.69.3 reported two high and two low OpenSSL package/advisory pairs in the cached AMD64 image. The release now requires Alpine libssl3 and libcrypto3 at 3.5.9-r2 or newer. The patched AMD64 image `sha256:d5043d1c6aaede13766aeaaa71b515342045c969e4e8b73ac5e05d20fdfcd248` reported zero vulnerable package/advisory pairs and zero secrets. Bandit reported zero findings, pip-audit reported zero known vulnerabilities in runtime and test pin sets, and 35 regression tests passed. The new same-origin document endpoint serves one fixed public file as plain text. Browser and deployment evidence are collected separately.

Render deployed `0b3ad3210d860f38a2a65b9c3063efefb3c00d16`; the build log reports libssl3 and libcrypto3 at 3.5.9-r2. The hosted image is independently built and its bytes were unavailable for comparison with the scanned artifact. Both [push validation](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/46662869559) and [pull-request validation](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/actions/runs/46662884715) passed. The post-deployment public smoke checks passed. The publication commit also includes a new set of synthetic public screenshot captures, endpoint observations and a separately labeled benchmark reproduction. No browser chrome or dashboard capture is included. Only the verified public hostnames and synthetic test output are intended for disclosure.
