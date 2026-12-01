# Publication summary

Enterprise agents can be permitted to retrieve a record while being prohibited from sending its sensitive fields to a model or returning them to a user. Project 08 demonstrates those decisions at separate security boundaries using a synthetic RAG, MCP and API corpus.

FastAPI and Pydantic enforce finite selectors. Deterministic recognizers feed field-, role-, purpose- and stage-aware policy. Request-local SQLite stores Fernet-encrypted token mappings. The simulated model emits chunks that are assembled and validated before release. Auditing captures metadata, decisions and timings.

| Evidence | Result |
|---|---|
| Automated tests | 35 passed |
| Failure injection | 18 of 18 passed |
| Local application | Desktop browser, loopback HTTP and local non-root container smoke passed |
| SAST | Bandit 1.9.4 reported zero findings |
| Dependency advisories | pip-audit checked 25 pins with zero known vulnerabilities |
| Container security | Debian image rejected. Replacement Alpine ARM64 and AMD64 images returned zero Trivy package or secret findings. |
| Other security gates | See [release audit](../../docs/security-audits/08-enterprise-ai-data-security.md) |
| Public project URL | [Project 08 on GitHub](https://github.com/santosh-sinha-tech/data-platform-production-lab-public/tree/main/projects/08-enterprise-ai-data-security) |
| Live demo URL | [Free Render deployment](https://elevatemantra-ai-data-security.onrender.com) |

## Five findings

1. Tenant isolation stopped unauthorized retrieval even with the disclosure checks switched off for the synthetic baseline.
2. The analyst/support path received an opaque token at the model boundary. Token recovery required the reviewer role, investigation purpose and matching tenant.
3. The gateway redacted a sensitive value split across two simulated output chunks before returning the final response.
4. On three sizes of the same template mix, precision, recall and F1 were each 83.3%. The benign numeric false positive and spaced identifier miss show how detector limitations affect utility and security.
5. The eight defined disclosure fixtures leaked in the baseline and were held or transformed in the protected run. With one worker, protected p95 was 0.268 ms versus baseline p95 of 0.117 ms. This in-process measurement excludes real provider and network latency.

The connector and model adapters are simulations. Broader recognizers improve coverage at the cost of complexity and potential false positives. Full-output buffering trades time to first byte for a clear validation boundary. The vault is ephemeral and the limiter is instance-wide. See the [benchmark evidence](results/benchmark.md) and [threat model](architecture/threat-model.md).
