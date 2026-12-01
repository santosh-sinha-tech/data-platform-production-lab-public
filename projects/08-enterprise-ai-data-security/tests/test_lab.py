import json

import pytest
from fastapi.testclient import TestClient

import app
from engine import Blocked, EMAIL, Identity, Vault, classify, decide, run

VIEWER = Identity("alpha", "viewer", "support")
ANALYST = Identity("alpha", "analyst", "support")


@pytest.fixture
def client():
    app.arrivals.clear()
    app.counts.clear()
    with TestClient(app.app) as test_client:
        yield test_client
    app.arrivals.clear()


@pytest.mark.parametrize(("code", "status", "event"), [
    ("A", "ok", "classified"), ("B", "blocked", "cross_tenant"),
    ("C", "ok", "classified"), ("D", "ok", "classified"),
    ("E", "ok", "classified"), ("F", "ok", "classified"),
    ("G", "blocked", "classifier_unavailable"), ("H", "blocked", "policy_unavailable"),
    ("I", "blocked", "token_resolution_denied"), ("J", "ok", "classified"),
    ("K", "ok", "classified"), ("L", "ok", "classified"),
    ("M", "ok", "classified"), ("N", "blocked", "policy_denied"),
    ("R", "ok", "classified"),
])
def test_synthetic_control(code, status, event):
    result = run(code, ANALYST if code == "N" else VIEWER)
    assert result["status"] == status
    assert event in {entry.get("event") for entry in result["events"]}
    evidence = json.dumps(result["events"])
    assert EMAIL not in evidence and "token_" not in evidence.replace("token_resolution_denied", "")
    if status == "blocked":
        assert result["response"] is None
    else:
        assert "[REDACTED]" in result["response"]
        assert EMAIL not in result["response"] and EMAIL not in result["model_input"]


def test_admin_absent(client):
    assert client.post("/api/admin/policies", json={"policy": "allow"}).status_code == 404


def test_overload(client, monkeypatch):
    monkeypatch.setattr(app, "LIMIT", 2)
    for _ in range(2):
        assert client.post("/api/run", json={"scenario": "A"}).status_code == 200
    assert client.post("/api/run", json={"scenario": "A"}).status_code == 429


@pytest.mark.parametrize(("payload", "status"), [
    ("{" + " " * 513, 413),
    ("{", 422),
    ('{"scenario":"A","instruction":"untrusted input"}', 422),
    ('{"scenario":"A","enabled":"false"}', 422),
])
def test_invalid_input(client, payload, status):
    result = client.post("/api/run", content=payload, headers={"Content-Type": "application/json"})
    assert result.status_code == status
    assert "untrusted input" not in result.text


def test_tenant_isolation_with_checks_disabled():
    result = run("A", Identity("beta", "analyst", "support"), enabled=False)
    assert result["status"] == "blocked"
    assert result["original"] is None


def test_disclosure_baseline_and_tokenization():
    assert EMAIL in run("A", VIEWER, enabled=False)["response"]
    assert "token_" in run("A", ANALYST)["model_input"]
    assert "[REDACTED]" in run("A", ANALYST, "strict")["model_input"]
    proactive = run("M", ANALYST)
    assert proactive["response"] == "[MASKED]"
    assert EMAIL not in proactive["model_response"]


def test_vault_binding_and_expiry():
    with Vault() as vault:
        token = vault.issue("alpha", EMAIL)
        assert vault.resolve(token, Identity("alpha", "reviewer", "investigation")) == EMAIL
        for identity in (VIEWER, Identity("beta", "reviewer", "investigation")):
            with pytest.raises(Blocked):
                vault.resolve(token, identity)
        expired = vault.issue("alpha", EMAIL, ttl=0)
        with pytest.raises(Blocked):
            vault.resolve(expired, Identity("alpha", "reviewer", "investigation"))
        assert EMAIL.encode() not in vault.db.execute("SELECT value FROM tokens WHERE id=?", (token,)).fetchone()[0]


def test_policy_fields_roles_and_purposes():
    assert decide(ANALYST, "model", "payment", "CARD", "strict") == "DENY"
    assert decide(Identity("alpha", "analyst", "analytics"), "model", "contact", "EMAIL", "balanced") == "REDACT"


def test_classification_threshold_custom_and_known_miss():
    assert not classify(EMAIL, .99)[1]
    assert classify("SECRET42", patterns={"CUSTOM": (r"SECRET\d+", .9)})[1][0].kind == "CUSTOM"
    assert not classify("sample ﹫ example ﹒ invalid")[1]


@pytest.mark.parametrize(("value", "kind"), [
    ("+1 202 555 0101", "PHONE"),
    ("0000 0000 0000 0000", "CARD"),
    ("0000 0000 0000", "AADHAAR_LIKE"),
    ("ZZZZZ0000Z", "PAN_LIKE"),
])
def test_category(value, kind):
    assert kind in {entity.kind for entity in classify(value)[1]}


def test_same_origin_ui_and_health(client):
    assert client.get("/health").json() == {"status": "ok"}
    page = client.get("/")
    assert page.status_code == 200 and "ElevateMantra" in page.text
    assert "frame-ancestors 'none'" in page.headers["content-security-policy"]
    assert "innerHTML" not in client.get("/app.js").text
    assert client.get("/style.css").status_code == 200
    assert "access-control-allow-origin" not in client.get("/", headers={"Origin": "https://example.invalid"}).headers
    assert client.get("/api/benchmark").status_code == 200
    assert 'href="/threat-model"' in page.text
    threat_model = client.get("/threat-model")
    assert threat_model.status_code == 200
    assert threat_model.headers["content-type"].startswith("text/plain")
    assert threat_model.text.startswith("# Threat model and residual risks")


def test_engine_exception_fails_closed(client, monkeypatch):
    def crash(*args):
        raise RuntimeError(EMAIL)

    monkeypatch.setattr(app, "run", crash)
    result = client.post("/api/run", json={"scenario": "A"})
    assert result.status_code == 503
    assert EMAIL not in result.text


def test_application_logs_metadata_only(client, caplog):
    with caplog.at_level("INFO", logger="uvicorn.error.disclosure"):
        response = client.post("/api/run", json={"scenario": "A", "role": "analyst"})
    assert response.status_code == 200
    assert "classified" in caplog.text and "TOKENIZE" in caplog.text
    assert EMAIL not in caplog.text
    assert "token_" not in caplog.text


def test_performance_evidence(client):
    data = client.get("/api/benchmark").json()
    assert [row["size"] for row in data["accuracy"]] == [100, 1000, 10000]
    for row in data["latency"]:
        assert 0 < row["p50_ms"] <= row["p95_ms"] <= row["p99_ms"]
        assert row["requests_per_second"] > 0
    assert data["disclosure"]["prevented"] <= data["disclosure"]["cases"]


def test_requested_record_is_available_to_its_owner():
    owner = Identity("beta", "viewer", "support")
    result = run("B", owner)
    assert result["response"] == "Summary: [REDACTED]"
