# Publication summary

Enterprise agents can be permitted to retrieve a record while being prohibited from sending its sensitive fields to a model or returning them to a user. Project 08 demonstrates those decisions at separate security boundaries using a synthetic RAG, MCP and API corpus.

FastAPI and Pydantic enforce finite selectors. Deterministic recognizers feed field-, role-, purpose- and stage-aware policy. Request-local SQLite stores Fernet-encrypted token mappings. The simulated model emits chunks that are assembled and validated before release. Auditing captures metadata, decisions and timings.

| Evidence | Result |
|---|---|
| Automated tests | 35 passed |
| Failure injection | 18 of 18 passed |
| Live application | Public Chrome review at desktop, tablet and mobile widths. HTTPS regression smoke passed after redeployment. |
| SAST | Bandit 1.9.4 reported zero findings |
| Dependency advisories | pip-audit checked 25 pins with zero known vulnerabilities |
| Container security | Independent scan found two high and two low OpenSSL package/advisory pairs in the cached AMD64 build. Patched AMD64 rebuild returned zero vulnerability and secret findings. Render build logs confirmed both patched packages. The hosted artifact was unavailable for an independent byte-level scan. |
| Independent results | [Audit and prioritization](review/PRE_PUBLICATION_AUDIT.md), [scorecard](review/REVIEW_SCORECARD.md), [live validation and screenshots](review/LIVE_VALIDATION_RESULTS.md) |
| Other security gates | See [release audit](../../docs/security-audits/08-enterprise-ai-data-security.md) |
| Public project URL | [Project 08 on GitHub](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/tree/main/projects/08-enterprise-ai-data-security) |
| Live demo URL | [Free Render deployment](https://elevatemantra-ai-data-security.onrender.com) |

## Five findings

1. Tenant isolation stopped unauthorized retrieval even with the disclosure checks switched off for the synthetic baseline.
2. The analyst/support path received an opaque token at the model boundary. Token recovery required the reviewer role, investigation purpose and matching tenant.
3. The gateway redacted a sensitive value split across two simulated output chunks before returning the final response.
4. On three sizes of the same template mix, precision, recall and F1 were each 83.3%. The benign numeric false positive and spaced identifier miss show how detector limitations affect utility and security.
5. The eight defined disclosure fixtures leaked in the baseline and were held or transformed in the protected run. With one worker, published protected/baseline p95 was 0.268/0.117 ms. The independent rerun measured 0.340/0.148 ms. This in-process measurement excludes real provider and network latency.

The architecture separates retrieval, model ingress, and user egress. The application uses Python, FastAPI, Pydantic, SQLite, Fernet, Uvicorn, Alpine Docker, Render Free and GitHub Actions. The connector and model adapters are simulations. Broader recognizers improve coverage at the cost of complexity and potential false positives. Full-output buffering trades time to first byte for a clear validation boundary. The vault is ephemeral and the limiter is instance-wide. See the [benchmark evidence](results/benchmark.md) and [threat model](architecture/threat-model.md).
