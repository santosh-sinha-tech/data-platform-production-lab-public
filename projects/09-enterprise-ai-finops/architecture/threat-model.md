# Threat model

The trust boundary is HTTPS client → ingress → single API process → one isolated SQLite database per strategy run. Build dependencies, browser code and release evidence are supply-chain inputs. The only business records are generated from a seed inside that run.

| Threat | Control | Evidence and remaining exposure |
| --- | --- | --- |
| Tenant spoofing or cross-tenant reads | Fixed server-generated tenant identifiers, no tenant data API, isolated temporary ledgers, attribution check during settlement | API isolation and ledger mismatch tests. Enterprise identity and row-level security are future work. |
| Duplicate charging or budget races | Composite attempt key, idempotent settlement, transactional check of spent + held, four budget scope updates under one write lock | Duplicate, concurrent reservation, period-boundary and failure tests. Recovery after external billing would require a durable outbox. |
| Malformed input and untrusted browser text | Strict schemas, bounded streamed body, JSON media type, parameterized queries, DOM text nodes, no administrative mutation routes | Invalid body, type and oversized workload tests. No user text field. |
| Anonymous resource exhaustion | 1,000 interactive requests, bounded attempt chain, two active replays, 4 KiB payload, 5 s body deadline, 20 submissions per source/minute, bounded limiter map | Unit/API checks. With forwarded addresses disabled, shared ingress may pool visitors into one rate bucket. Treat forwarded IPs as trusted only behind a known proxy. |
| Cross-origin or embedded interaction | Same-origin API, CSP, frame denial, no CORS allow headers, no cookies, no browser-managed auth | Header and Origin tests, browser console verified locally. HSTS applies on the HTTPS hosting endpoint. |
| Artifact or credential disclosure | Non-root process, allowlisted assets, Docker copy allowlist, ignored cache and SQLite files, staged-tree and range scans | Local/security evidence in the audit record. No cloud credential or identifying workload data required. |
| Supply-chain vulnerabilities | Pinned Python and npm dependencies, base digest, automated scanner workflow and explicit deployment trigger | Audit scope and version record in repository audit. A weekly database refresh can detect new findings after release. |
| Stale dashboard results | No-store server and request caching, monotonically increasing UI generation guard | Browser intercept delays an older response and verifies that it cannot overwrite the newer seed. |

Production controls would also require authenticated identities, provider contract enforcement, durable region-aware accounting, operational incident drills and an independently reviewed deployment.
