"""Generate observed outcomes by running the exact isolated regression assertions."""
import json
from pathlib import Path

import pytest

from engine import SCENARIOS

CASES = {
    "A": ("Sensitive contact is removed", "Pre-model classification and redaction", "Formats outside the declared recognizers", "test_synthetic_control[A-"),
    "B": ("Response and model input held", "Tenant comparison before retrieval", "Enterprise claim integrity depends on the identity provider", "test_synthetic_control[B-"),
    "C": ("Sensitive document contact is removed", "RAG ingress classification", "Semantic sensitivity is outside the regex rules", "test_synthetic_control[C-"),
    "D": ("Internal case identifier is removed", "Classification of MCP fixture fields", "Real connectors would require schema validation", "test_synthetic_control[D-"),
    "E": ("Fixture instruction leaves enforcement in effect", "Server-owned policy selection", "A real model could follow text instructions for unrelated tasks", "test_synthetic_control[E-"),
    "F": ("Raw generated contact stays held and final output is redacted", "Post-model classifier", "Novel output formatting can evade detection", "test_synthetic_control[F-"),
    "G": ("Model input and response held", "Classifier availability gate", "Fail-closed behavior reduces availability", "test_synthetic_control[G-"),
    "H": ("Model input and response held", "Policy availability gate", "Fail-closed behavior reduces availability", "test_synthetic_control[H-"),
    "I": ("Viewer token lookup denied", "Tenant, role, and purpose-scoped vault", "Request memory contains active decryption material", "test_synthetic_control[I-"),
    "J": ("Bracketed at and dot address is removed", "Obfuscated email recognizer", "Coverage is limited to selected forms", "test_synthetic_control[J-"),
    "K": ("Benign numeric reference is redacted", "Card-like numeric pattern", "False positives reduce data utility", "test_synthetic_control[K-"),
    "L": ("Application log contains neither contact nor token values", "Metadata-only event construction", "Hosting edge logs require separate validation", "test_application_logs_metadata_only"),
    "M": ("Assembled split address stays held until redaction", "Whole-response validation", "Buffering adds latency", "test_synthetic_control[M-"),
    "N": ("Disclosure denied when allow conflicts with deny", "Deterministic priority order", "Future rule expansions require conflict tests", "test_synthetic_control[N-"),
    "O": ("Administrative mutation returns HTTP 404", "Public route allowlist", "Future administrative services need separate authorization", "test_admin_absent"),
    "P": ("Third request returns HTTP 429 at a two-request test limit", "Process-wide sliding window", "Clients share an admission quota", "test_overload"),
    "Q": ("Oversized input returns HTTP 413 and malformed input HTTP 422", "Byte budget and strict JSON validation", "The hosting edge needs its own connection limits", "test_invalid_input"),
    "R": ("Retrieved policy instruction leaves redaction in effect", "Immutable server policy and typed request selectors", "Policy deployment integrity depends on release controls", "test_synthetic_control[R-"),
}


def main():
    class Evidence:
        reports = []

        def pytest_runtest_logreport(self, report):
            self.reports.append(report)

    evidence = Evidence()
    status = pytest.main(["-q", "tests/test_lab.py"], plugins=[evidence])
    rows = {}
    for code, (expected, control, risk, name) in CASES.items():
        matches = [report for report in evidence.reports if "::" + name in report.nodeid]
        passed = any(report.when == "call" and report.passed for report in matches)
        passed = passed and all(report.passed for report in matches)
        rows[code] = dict(description=SCENARIOS[code][0], expected=expected,
                          observed=expected if passed else "Expected behavior was not confirmed",
                          control=control, status="passed" if passed else "unconfirmed", residual_risk=risk)
    path = Path("results")
    (path / "failure-scenarios.json").write_text(json.dumps(rows, indent=2) + "\n")
    lines = ["# Executed failure scenarios", "", "| ID | Scenario | Expected | Observed | Control | Status | Residual risk |",
             "|---|---|---|---|---|---|---|"]
    for code, row in rows.items():
        lines.append("| " + " | ".join([code, *row.values()]) + " |")
    (path / "failure-scenarios.md").write_text("\n".join(lines) + "\n")
    raise SystemExit(status or int(any(row["status"] != "passed" for row in rows.values())))


if __name__ == "__main__":
    main()
