from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from sqlite3 import IntegrityError

import pytest
from fastapi.testclient import TestClient

from finops.app import app, window
from finops.gateway import execute, process, quote
from finops.ledger import Ledger
from finops.report import detect, historical_baseline, replay, summarize
from finops.workload import CENT, STRATEGIES, Settings, generate


@pytest.fixture
def ledger(tmp_path):
    store = Ledger(str(tmp_path / 'test.sqlite'))
    yield store
    store.close()


@pytest.fixture
def client():
    window.clear()
    with TestClient(app) as test:
        yield test
    window.clear()


def test_duplicate_usage_event(ledger):
    settings = Settings(scenario='duplicate')
    request = next(generate(settings))
    event = execute(request, settings, 'premium', 0, None)
    assert ledger.reserve(request, settings, event.total) == 'reserved'
    assert ledger.settle(request, settings, [event, event], 'completed', True) == 'settled'
    assert ledger.settle(request, settings, [event], 'completed', True) == 'duplicate'
    assert ledger.reserve(request, settings, event.total) == 'duplicate'
    assert ledger.anchor.execute('SELECT COUNT(*) FROM attempt').fetchone()[0] == 1


def test_concurrent_budget_reservation(ledger):
    settings = Settings(tenant_budget_cents=10, app_budget_cents=10, daily_budget_pct=100)
    request = next(generate(settings))
    with ThreadPoolExecutor(max_workers=12) as pool:
        statuses = list(pool.map(lambda index: ledger.reserve(replace(request, id=index), settings, CENT),
                                 range(32)))
    assert statuses.count('reserved') == 10
    assert statuses.count('budget rejected') == 22
    assert {row[0] for row in ledger.anchor.execute('SELECT held FROM budget')} == {10 * CENT}


def test_budget_exhaustion():
    report = replay(Settings(tenant_budget_cents=0), 'premium')
    assert report['budget_rejected'] == report['count']
    assert report['direct'] == 0 and report['reconciled'] and report['budget_ok']


def test_incorrect_tenant_attribution(ledger):
    settings = Settings()
    request = next(generate(settings))
    event = execute(request, settings, 'premium', 0, None)
    ledger.reserve(request, settings, event.total)
    with pytest.raises(ValueError, match='attribution'):
        ledger.settle(replace(request, tenant='wrong-tenant'), settings, [event], 'completed', True)
    assert ledger.anchor.execute('SELECT COUNT(*) FROM attempt').fetchone()[0] == 0


@pytest.mark.parametrize(('scenario', 'label'), [
    ('token-growth', 'Token volume'),
    ('retry-storm', 'Retry frequency'),
    ('fallback', 'Fallback frequency'),
    ('tool-surge', 'Tool frequency'),
    ('tenant-spike', 'Atlas expenditure'),
    ('price-change', 'Price differs from catalog baseline'),
    ('duplicate', 'Duplicate execution IDs'),
])
def test_anomaly_fixtures(scenario, label):
    settings = Settings(requests=360, scenario=scenario, tenant_budget_cents=10000,
                        app_budget_cents=10000, anomaly_multiplier=1.3)
    report = replay(settings, 'cheapest')
    alert = next(row for row in detect(report, historical_baseline(), settings) if row['label'] == label)
    assert alert['expected'] and alert['detected']


def test_failed_model_invocation(ledger):
    settings = Settings(scenario='model-failure')
    request = next(generate(settings))
    process(ledger, request, settings, 'cheapest')
    statuses = ledger.anchor.execute('SELECT status FROM attempt').fetchall()
    assert len(statuses) == 3 and all(row[0] == 'model failed' for row in statuses)


def test_fallback_cost_escalation(ledger):
    settings = Settings(scenario='fallback')
    request = next(generate(settings))
    process(ledger, request, settings, 'cheapest')
    costs = ledger.anchor.execute('SELECT model, model_cost, fallback FROM attempt ORDER BY execution_id').fetchall()
    assert [row[0] for row in costs] == ['economy', 'economy', 'premium']
    assert costs[-1][1] > costs[0][1] and costs[-1][2] == 1


def test_missing_pricing_configuration(client):
    assert client.post('/api/run', json={'pricing': {'economy': {}}}).status_code == 422


def test_price_update():
    original = Settings()
    request = next(generate(original))
    updated = original.model_copy(update={'scenario': 'price-change'})
    assert quote(request, updated, 'premium')[0] == 3 * quote(request, original, 'premium')[0]


def test_quality_evaluation_failure():
    report = replay(Settings(scenario='evaluation-failure', requests=1), 'premium')
    assert report['direct'] > 0 and report['passed'] == 0 and report['per_pass'] is None


def test_no_quality_passing_outcomes():
    report = replay(Settings(quality=100, complex_pct=100), 'quality-aware')
    assert report['quality_rate'] == 0 and report['policy_rejected'] == report['count']
    assert report['per_pass'] is None and report['per_success'] is None and report['reconciled']


def test_metering_persistence_failure(ledger):
    settings = Settings()
    request = next(generate(settings))
    event = execute(request, settings, 'premium', 0, None)
    ledger.reserve(request, settings, event.total)
    ledger.anchor.execute("""CREATE TRIGGER fail_write BEFORE INSERT ON attempt
                             BEGIN SELECT RAISE(ABORT, 'injected failure'); END""")
    with pytest.raises(IntegrityError):
        ledger.settle(request, settings, [event], 'completed', True)
    assert ledger.anchor.execute('SELECT status FROM outcome').fetchone()[0] == 'reserved'
    assert all(row['spent'] == 0 and row['held'] == event.total
               for row in ledger.anchor.execute('SELECT * FROM budget'))
    ledger.anchor.execute('DROP TRIGGER fail_write')
    assert ledger.settle(request, settings, [event], 'completed', True) == 'settled'


def test_partial_workflow_failure():
    report = replay(Settings(scenario='partial-workflow', requests=90), 'cheapest')
    assert report['failed'] and report['tool'] and report['reconciled']


def test_invalid_request(client):
    assert client.post('/api/run', json={'quality': True}).status_code == 422
    assert client.post('/api/run', json={'company': 'unexpected'}).status_code == 422
    assert client.post('/api/run', content='{}').status_code == 415
    assert client.post('/api/run', content=b'{', headers={'content-type': 'application/json'}).status_code == 422


def test_oversized_request(client):
    assert client.post('/api/run', json={'requests': 1001}).status_code == 422
    oversized = b' ' * 5000
    assert client.post('/api/run', content=oversized, headers={'content-type': 'application/json'}).status_code == 413


def test_cross_tenant_access(client):
    assert client.get('/api/tenants/atlas/ledger').status_code == 404
    assert client.post('/api/run', json={'tenant': 'atlas'}).status_code == 422
    first = client.post('/api/run', json={'requests': 3, 'tenant_budget_cents': 0}).json()
    second = client.post('/api/run', json={'requests': 3}).json()
    assert first['strategies']['premium']['direct'] == 0 < second['strategies']['premium']['direct']


def test_reconciliation_mismatch(ledger):
    settings = Settings()
    process(ledger, next(generate(settings)), settings, 'premium')
    clean = summarize(ledger.anchor, settings, [1], 0, 1)
    assert clean['reconciled']
    ledger.anchor.execute('UPDATE budget SET spent=spent+1')
    assert not summarize(ledger.anchor, settings, [1], 0, 1)['reconciled']


@pytest.mark.parametrize('strategy', STRATEGIES)
def test_cost_per_passing_outcome(strategy):
    report = replay(Settings(requests=120), strategy)
    assert report['reconciled'] and report['budget_ok']
    assert report['fallback'] <= report['retry'] <= report['direct']
    assert report['per_pass'] == report['total'] / report['passed']
    assert report['quality_rate'] == report['passed'] / report['count']


def test_http_security_and_rate_limit(client):
    response = client.get('/')
    assert response.status_code == 200
    assert response.headers['cache-control'] == 'no-store'
    assert "frame-ancestors 'none'" in response.headers['content-security-policy']
    assert response.headers['x-content-type-options'] == 'nosniff'
    assert 'access-control-allow-origin' not in client.get('/health', headers={'Origin': 'https://example.org'}).headers
    assert client.get('/docs').status_code == 404
    for _ in range(20):
        assert client.post('/api/run', json={'quality': -1}).status_code == 422
    assert client.post('/api/run', json={}).status_code == 429


def test_checked_in_benchmark_evidence():
    path = Path('results/benchmark.json')
    if not path.exists():
        pytest.skip('Benchmark generation is still pending')
    import json
    data = json.loads(path.read_text())
    for row in data['samples']:
        assert row['reconciled'] and row['budget_ok'] and row['duplicate_events'] > 0
        assert row['gateway_ms']['50'] <= row['gateway_ms']['95'] <= row['gateway_ms']['99']


def test_monthly_limit_across_days(ledger):
    settings = Settings(tenant_budget_cents=3, app_budget_cents=8, daily_budget_pct=50)
    request = next(generate(settings))
    for index in range(4):
        daily = replace(request, id=index, timestamp=f'2026-11-{index + 1:02}T12:00:00+00:00')
        expected = 'reserved' if index < 3 else 'budget rejected'
        assert ledger.reserve(daily, settings, CENT) == expected
    december = replace(request, id=4, timestamp='2026-12-01T12:00:00+00:00')
    assert ledger.reserve(december, settings, CENT) == 'reserved'


def test_weighted_shared_allocation():
    report = replay(Settings(requests=20, shared_policy='direct-weighted'), 'premium')
    tenants = report['allocations']['tenant']
    assert sum(row['allocated'] for row in tenants) == CENT
    for tenant in tenants:
        assert abs(tenant['allocated'] * report['direct'] - tenant['cost'] * CENT) < report['direct']
