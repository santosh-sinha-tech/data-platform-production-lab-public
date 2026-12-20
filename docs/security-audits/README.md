# Project security audit index

Every project follows the repository-wide [security and privacy policy](../../SECURITY.md). New projects must add a report here using the [audit template](../security-audit-template.md); later releases must update the record. This index distinguishes earlier recorded evidence from checks performed now.

| Project | Existing evidence | Recorded scope/status | Remaining qualifications |
| --- | --- | --- | --- |
| 01 — Green Pipeline, Bad Data | [Release verification](../../projects/01-green-pipeline-bad-data/architecture/verification.md) | Historical verification records a redacted Gitleaks scan of the reviewed clone's reachable history with no leaks reported. | The document does not specify native versus Docker execution. This row is not a new scan or a dependency audit. |
| 02 — Small Files Performance Lab | [Publication review](../../projects/02-small-files-performance-lab/results/publication-review.md); recorded audit in the Project 02 development chat | Historical chat execution records Docker Gitleaks, redacted, exit 0, over `origin/main..HEAD`, covering two published Project 02 commits at that time; no leaks reported. Separate privacy and tracked-file checks were recorded. | The historical image used `latest`; an immutable digest was not recorded in that chat command. This row does not extend the scan to later commits or all repository history. |
| 03 — Enterprise RAG Evaluation Lab | [Project audit record](03-enterprise-rag-evaluation-lab.md); [verification and audit limitations](../../projects/03-enterprise-rag-evaluation-lab/architecture/verification.md) | Docker Gitleaks history/staged-tree scans and privacy checks passed; remediated dependency audit: 65 packages, zero known findings/skips. Python 3.11 tests and three-method benchmarks passed. | Release candidate `5f4af81` passed five-commit history and full-tree scans. Final audit-record commits are scanned before pushing; see the report for exact scope and limitations. |
| 04 — Enterprise LLM Gateway | [Project audit record](04-enterprise-llm-gateway.md); [verification](../../projects/04-enterprise-llm-gateway/architecture/verification.md) | Python 3.11 tests, failure drills, measured benchmarks, Docker and dependency audit pass; final tree/history scans recorded in audit. | Fresh publication audit passes; owner authorized public feature-branch publication. Single-process simulated scope; see audit for exact implementation SHA and final-commit verification. |
| 05 — AI Platform Observability | [Project audit record](05-ai-platform-observability.md); [verification](../../projects/05-ai-platform-observability/results/verification_report.md) | Python 3.11 tests, quick/full synthetic experiments, artifact reconciliation and live monitoring stack executed. Dedicated final tree/history evidence is in the audit record. | Owner authorized feature-branch publication after a fresh tree/history/privacy/dependency audit. Local reference only; production limits remain. No main merge authorized. |
| 06 — Enterprise Agent Reliability & Governance | [Project audit record](06-enterprise-agent-reliability.md); [executed verification](../../projects/06-enterprise-agent-reliability/results/verification_report.md) | Python 3.11 tests, quick/full failure experiments, arithmetic reconciliation, live API/restart and installed CLI executed. | Owner authorized feature-branch publication after fresh final tree/history/privacy/dependency checks. Final scanner scope and limits in audit record; simulated single-process lab, no main merge. |
| 07 — Enterprise MCP Security & Governance | [Project audit record](07-enterprise-mcp-security-governance.md), [executed verification](../../projects/07-enterprise-mcp-security-governance/results/verification_report.md) | Pinned SDK over stdio, pytest on Python 3.11 and 3.13, quick/full scenarios, evidence reconciliation, dependency audit and staged/history secret scans. | Local review only. Publication requires owner authorization and exact-range verification. |
| 08 — Enterprise AI Data Security & PII Protection | [Project audit](08-enterprise-ai-data-security.md) | Disclosure policy, vault, failure evidence, local benchmarks and release checks. | Free Render deployment and public HTTPS smoke verified. See audit for exact source and image scan scope. |
| 09 — Enterprise AI FinOps & Cost Intelligence | [Project audit](09-enterprise-ai-finops.md) | Budget and reconciliation invariants, local container/browser validation, benchmark evidence and fresh source/dependency/image checks. | Render Free live audit passed with disclosed latency and availability limitations. |

## Consolidation into main

The owner authorized merging Projects 02–06 into main on 2026-11-18. See the [fresh integration audit](main-integration-02-06.md) for complete base/head scope, tests, one optional skipped dense test, dependency remediation, privacy review and publication gates. Project 02 now has a [current project audit](02-small-files-performance-lab.md); earlier table entries retain their historical scope. Project 01 remains unchanged.

## New project checklist

1. Read `SECURITY.md` and `AGENTS.md` before implementation.
2. Keep secrets/private inputs out of the project from the start; use synthetic examples and ignored local caches/outputs.
3. Copy the report template to `docs/security-audits/NN-project-name.md`.
4. Execute and document staged privacy/artifact review and applicable engineering/dependency checks.
5. Use native or Docker Gitleaks for the required tree and publication-history scans; include inherited unpublished commits.
6. Record known public metadata, findings/remediation and all failed/skipped checks. Keep publication on HOLD while required checks remain unresolved.
7. Review and scan subsequent report/fix commits, obtain explicit publication authorization, and verify the remote SHA after any authorized push.

Projects 01 and 02 retain their original files and historical evidence. New reports supplement history; they do not retrospectively claim stronger audits than were actually performed.

- [10 · Release engineering](10-enterprise-ai-release-engineering.md)
