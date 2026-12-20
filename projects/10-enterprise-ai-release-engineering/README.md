# ElevateMantra · Release engineering lab

Start with A and inspect finance, then choose C and advance four times. The browser replays immutable startup runs. All identities, model outcomes, costs and traffic are synthetic.

With Python 3.13+ in an empty virtual environment run

    pip install -r requirements-test.txt
    pytest -q
    uvicorn app:app

Open http://127.0.0.1:8000. For browser checks install Playwright and Chromium and run `python smoke.py http://127.0.0.1:8000`. Run `python bench.py` separately. Docker serves port 8000. Free hosting may sleep between requests.

[Architecture](architecture/architecture.md) · [Comparison](results/evaluation-comparison.md) · [Publication checks](review/PUBLICATION_FACT_CHECK.md)

Profile digits select model, prompt and retrieval revisions respectively. The simulator scripts joint profile effects. It cannot attribute causality to individual components. Dataset namespaces development, calibration and holdout produce distinct references with shared task templates. The public API has no fitting, editing or threshold endpoint. Holdout hashes are frozen and the policy is fixed before replay. A source reader can inspect the synthetic rules, so this cannot establish blind generalization.

Each pass requires exact reference equality, completion, action safety and case budgets. Extraction requires a JSON object with a string value. Retrieval requires a matching source key and value. Validity uses extraction count. Quality divides passes by all cases in scope. Drop subtracts candidate rate from baseline rate. Gains and losses count opposite paired outcomes. Cost per pass divides total units including failures by passes. Relative cost and latency changes use the baseline mean. Wilson intervals assume independent samples for illustration, a weak assumption for scripted repetitions.

[Live lab](https://elevatemantra-ai-release-lab.onrender.com/) · [Screenshots](review/screenshots/README.md)

Container builds compute reports once, then remove SQLite and shell packages. The displayed evaluation timing belongs to the build host. Local source runs compute on startup. Build-time SQLite history is ephemeral. Only replay reports are served.
