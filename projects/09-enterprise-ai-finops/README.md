# Project 09 — Enterprise AI FinOps & Cost Intelligence Lab

**ElevateMantra** · The cheapest AI request is not necessarily the cheapest successful business outcome.

The dashboard compares fixed premium, cheapest eligible, and quality-aware routing on identical synthetic requests. Change workload mix, model rates, budgets, latency targets or failure cases. Inspect the submitted outcomes, independent attribution views, and the cost of recovery attempts.

## Run locally

```sh
python3.13 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements-test.txt
python -m uvicorn finops.app:app --host 127.0.0.1 --port 8000 --no-proxy-headers
```

Open [the local dashboard](http://127.0.0.1:8000). The default replay runs on load. Choose **Retry storm**, select **Run scenario**, and compare quality pass rate with cost per passing outcome. Set the application monthly budget to 1¢ to see rejected reservations. Open advanced settings to adjust the daily cap, simulate several calendar days or enter prices.

`docker compose up --build --wait` runs the same app in a non-root, read-only container with bounded temporary SQLite storage. Use `docker compose down` to stop it.

## Verify and reproduce

```sh
python -m pytest -q
python -m scripts.reports
python -m scripts.benchmark --hardware 'CPU model' --counts 1000 10000 100000 --repeats 2
npm ci
npx playwright install chromium
npm run browser -- http://127.0.0.1:8000 /tmp/finops-browser-review
```

- [Architecture and metric formulas](architecture/architecture.md)
- [Threat model](architecture/threat-model.md)
- [Routing results](results/routing-comparison.md) and [cost reconciliation](results/cost-reconciliation.md)
- [Benchmarks](results/benchmark.md), [failure scenarios](results/failure-scenarios.md) and [labeled anomalies](results/anomalies.md)
- [Publication summary and review status](PUBLICATION_SUMMARY.md)

Prices, model latency and quality are simulated assumptions. The lab calls no model provider and uses no customer records. Routing passes depend on the seed, workload composition, quality and latency constraints, and budget. Shared cost is illustrative and excluded from hard direct-spend caps.

## Public deployment

The [Render blueprint](render.yaml) describes a separate free service. It requires a Render workspace with capacity for another free web service. Select this project's blueprint path and branch. Automatic deployment is disabled so the tested revision can be selected explicitly. The default dashboard binds to the platform-provided port and exposes `/health`.

Render Free can spin down after 15 minutes of inactivity and take about a minute to wake. Free compute hours are shared by the workspace. Keep prior labs' availability in mind when checking capacity. [Render free-service limits](https://render.com/docs/free)

[Open Project 09 on Render](https://elevatemantra-ai-finops.onrender.com/). See the [live validation record](review/LIVE_VALIDATION_RESULTS.md) for browser timing, security checks and limitations. Public sources and the brand site are linked here. [GitHub repository](https://github.com/santosh-sinha-tech/data-platform-production-lab-public) · [ElevateMantra](https://www.elevatemantra.com/)
