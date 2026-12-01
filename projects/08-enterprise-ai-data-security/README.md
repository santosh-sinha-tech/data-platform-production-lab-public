# Project 08 — Enterprise AI Data Security & PII Protection

**ElevateMantra** · Data access authorization does not automatically imply disclosure authorization.

This lab separates tenant retrieval, transfer to a simulated model, and release to a user. It shows policy decisions, a request-scoped encrypted token vault, whole-response validation, and failure behavior. The selectable roles and tenants are synthetic simulation inputs. Source records, prompts, RAG and MCP fixtures, and model outputs are predefined.

[Open the public demo](https://elevatemantra-ai-data-security.onrender.com/). Render Free can take about a minute to wake after inactivity.

## Run locally

From this directory with Python 3.11 or newer:

```sh
python3 -m venv .venv
.venv/bin/pip install -r requirements-test.txt
.venv/bin/python -m pytest -q
PYTHONPATH=. .venv/bin/python scripts/failures.py
PYTHONPATH=. .venv/bin/python scripts/benchmark.py
.venv/bin/python -m uvicorn app:app --no-access-log --no-server-header
```

After starting Uvicorn, open `http://127.0.0.1:8000/` on the same computer. Start with Customer PII and compare viewer with analyst. Split model output shows why each chunk cannot be inspected in isolation. Disabling disclosure checks leaves tenant isolation and API admission controls active. The administrative, rate-limit, and oversized-body cases display evidence from isolated verification runs.

## Review

- [Architecture and enterprise sizing](architecture/architecture.md)
- [Threat model and known limitations](architecture/threat-model.md)
- [Runbooks](architecture/runbooks.md)
- [Executed failure injections](results/failure-scenarios.md)
- [Measured benchmark](results/benchmark.md) and [JSON](results/benchmark.json)
- [Repository release audit](../../docs/security-audits/08-enterprise-ai-data-security.md)
- [Publication summary](PUBLICATION_SUMMARY.md)
- [Independent pre-publication audit](review/PRE_PUBLICATION_AUDIT.md)

## Deployment

`docker compose up --build -d` uses a loopback port, read-only filesystem, resource limits and a non-root user. The image pins the Alpine Python base by digest, applies distribution security updates at build time, and removes pip from the runtime. A public deployment requires a scanned image and a configured HTTPS host. The candidate free-tier target is a Render Docker web service with this directory as root, health path `/health`, `DEMO_HTTPS=1`, and automatic deploys disabled until gates pass. Run `python scripts/smoke.py https://<deployed-host>` against the real endpoint. Render free instances can spin down after 15 idle minutes, start on demand, and discard local files. [Render free service limits](https://render.com/docs/free)

[Open the verified live demo](https://elevatemantra-ai-data-security.onrender.com). Render uses Free compute, a `/health` probe, HTTPS security headers, and manual deployments from the audited feature branch.

## Production readiness

This lab runs on one process, one shared rate limit and synthetic fixtures. Deployment with enterprise data would require authenticated claims, explicit source and destination contracts, managed keys, validated telemetry retention, distributed quotas and broader classification validation. Application policy and classifier outages are injected locally, and model output is deterministic. The benchmark characterizes these fixtures and this runtime.
