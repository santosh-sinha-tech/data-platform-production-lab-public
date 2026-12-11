# Security and privacy audit — Project 09: Enterprise AI FinOps

## Scope and release identity

- Review date: December 9, 2026, Asia/Kolkata. Engineering self-review.
- Destination: public GitHub repository `santosh-sinha-tech/data-platform-production-lab-public`. Candidate branch `codex/09-enterprise-ai-finops`, intended integration target `main`.
- Verified remote base: `70a3cd75e43ee52f825add2278f89e44ff66ec8e`.
- Audited implementation head: `fadf7c351a171ed5c439e5a9fb6940364f3ad020`. This audit-record commit is scanned with the complete range separately before any push. No inherited unpublished commits.
- Scope: tracked-tree snapshot, complete unpublished range, direct Project 09 code and dependencies, container, UI and evidence. Previously published source is included in the snapshot scan. This is not a new manual review of Projects 01–08. The December 11 follow-up adds public Render runtime, browser and screenshot evidence.

## Executed checks

| Check | Command or method | Version / immutable identity | Disposition |
| --- | --- | --- | --- |
| Staged paths and whitespace | `git diff --cached --name-status`, `git diff --cached --check`; verify prefix allowlist | Git 2.50.1 | PASS. Project 09, its Actions workflow, and audit records only. |
| Dedicated staged/working tree secret scan | `git checkout-index --all --prefix=<snapshot>/` and `gitleaks dir /scan --redact=100 --no-banner` in Docker | Gitleaks 8.30.1, `sha256:c00b6bd0aeb3071cbcb79009cb16a60dd9e0a7c60e2be9ab65d25e6bc8abbb7f` | PASS. No leaks found. |
| Dedicated history secret scan | `gitleaks git /repo --log-opts=70a3cd75e43ee52f825add2278f89e44ff66ec8e..HEAD --redact=100 --no-banner`; also ran `--log-opts=--all` locally | Same Gitleaks image | PASS for implementation range and the 26 commits visible in the isolated clone at implementation head. |
| Privacy and artifact review | Search staged additions for private home paths, personal mailboxes and credential-like content; inspect render screenshots and expected file types | Git 2.50.1 and manual review | PASS for new files and new commit identities. Existing public base metadata is outside scope and was preserved. |
| Python tests and static checks | `python -m pytest -q`, `node --check static/lab.js`, `node --check scripts/browser.cjs`, deterministic report regeneration and Git comparison | Python 3.13.3, pytest 9.2.0 | PASS. Thirty tests. TestClient emitted one upstream transport deprecation warning. |
| Static security | `bandit -r finops scripts` | Bandit 1.9.4 | PASS. Zero unsuppressed findings. Four narrowly documented suppressions cover deterministic simulation and the fixed benchmark subprocess. Replaced interpolated reporting SQL with bound dimension input and a computed ledger view. |
| Python dependency vulnerabilities | `pip-audit -r requirements-test.txt --disable-pip --no-deps`, `pip check` | pip-audit 2.10.1 | PASS. No known vulnerabilities or unsatisfied requirements. Scope covers test and runtime pins. Python version pins do not include hashes. |
| Browser dependency advisories | `npm audit --audit-level=high` against Playwright lock | npm 10.9.2 | PASS. Zero known vulnerabilities reported. |
| Image vulnerabilities and secrets | Trivy `image --input /image.tar --scanners vuln --severity HIGH,CRITICAL --exit-code 1`; separate `--scanners secret --exit-code 1` | Trivy 0.69.3, `sha256:bcc376de8d77cfe086a917230e818dc9f8528e3c852f7b1aff648949b6258d1c`; DB updated 2026-12-09 01:22 UTC | PASS. Zero High/Critical and zero image secrets in final Linux AMD64 image `sha256:df0ca1259b49000523e66d0327418c604a7cd4b98b5d327504c9888bb4e32c89`. Trivy warned about advisory coverage for Alpine version metadata and third-party SBOM accuracy. |
| Dependency licenses | `pip-licenses --format=json --packages ...` for 14 runtime packages, and npm lock/package license review | pip-licenses 6.0.1 | MIT, BSD-3-Clause, Apache-2.0 and PSF-2.0 runtime metadata. Playwright tooling uses Apache-2.0. Permit required license notices already distributed with the packages. |
| Relevant OWASP controls | API validation and size, scope tampering, rate ceilings, CSP and header checks, no CORS allow, generic errors, browser stale response; restricted non-root container smoke | pytest and Playwright 1.65.2/Chrome 158 | PASS locally. No claim of a comprehensive penetration test or public certification. |
| Free-host ingress and public screenshots | HTTPS health/header checks, deployed SHA verification and browser suite with eleven screenshots | Chrome 158 and Render Free | PASS for ingress, browser and screenshot scope. Idle wake-up was not measured. |

## Provenance and public metadata

The seeded simulator generates all requests, outcomes and ledger entries locally. No customer, employee, credential, raw server log or bulk dataset is included. Evidence intentionally retains public repository and brand URLs, the established GitHub noreply author identity, public version/digest identifiers, synthetic names and seeds, sanitized Apple M4/macOS/Python benchmark attributes, browser versions, measurements and synthetic dashboard screenshots. Screenshot artifacts are about 1.6 MiB in total. The project excludes local caches, databases, dependency installations and env files.

## Gate decision

The public deployment and HTTPS audit closed the publication blocker. Approval carries the service limits in the [live validation record](../../projects/09-enterprise-ai-finops/review/LIVE_VALIDATION_RESULTS.md). The follow-up evidence is subject to the final staged-tree and commit-range scans and CI. The Actions workflow includes a weekly Wednesday 04:23 UTC scan. GitHub runs scheduled workflows from the default branch, so this cadence begins when the workflow reaches `main`.
