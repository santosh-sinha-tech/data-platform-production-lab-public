"""Cost views with explicit denominators and overlapping dimensions."""
from collections import defaultdict
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from .gateway import process
from .ledger import Ledger
from .workload import CENT, STRATEGIES, Settings, generate



def percentile(sorted_values, p):
    index = (len(sorted_values) * p + 99) // 100 - 1
    return sorted_values[max(index, 0)] if sorted_values else None


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def summarize(db, settings, timing, duplicates, elapsed):
    count, successes, passed, rejected = db.execute("""
        SELECT count(*), sum(status='completed'), sum(passed),
               sum(status='budget rejected') FROM outcome
    """).fetchone()
    stats = db.execute("""
        SELECT count(*) AS attempts, coalesce(sum(a.cost),0) AS direct,
               coalesce(sum(a.retry*(a.cost)),0) AS retry,
               coalesce(sum(a.fallback*(a.cost)),0) AS fallback,
               coalesce(sum(a.retrieval),0) AS retrieval,
               coalesce(sum(a.tool),0) AS tool,
               coalesce(sum(a.input+a.output),0) AS tokens,
               coalesce(sum(a.tool_count),0) AS tools,
               coalesce(sum(CASE WHEN o.status!='completed' THEN a.cost END),0) AS failed,
               coalesce(sum(CASE WHEN o.status='completed' THEN a.cost END),0) AS completed_direct,
               coalesce(sum(CASE WHEN o.status='completed' AND o.passed=0 THEN a.cost END),0)
                   AS quality_failed_direct,
               coalesce(sum(a.retry),0) AS retries, coalesce(sum(a.fallback),0) AS fallbacks
        FROM attempt_cost a JOIN outcome o ON o.id=a.request_id
    """).fetchone()
    stats = dict(stats)
    direct = stats['direct']
    allocations = {}
    for dimension in ('tenant', 'app', 'workflow', 'model'):
        dimensions = db.execute("""
            SELECT CASE ? WHEN 'tenant' THEN o.tenant WHEN 'app' THEN o.app
                          WHEN 'workflow' THEN o.workflow ELSE a.model END AS label,
                   sum(a.cost) AS cost, count(*) AS attempts, sum(a.passed) AS passed,
                   avg(a.quality) AS avg_quality
            FROM attempt_cost a JOIN outcome o ON a.request_id=o.id
            GROUP BY label ORDER BY label
        """, (dimension,)).fetchall()
        allocations[dimension] = [dict(row) for row in dimensions]

    shared = settings.shared_cents * CENT
    tenants = allocations['tenant']
    weights = [tenant['cost'] for tenant in tenants] if settings.shared_policy == 'direct-weighted' else []
    if not sum(weights):
        weights = [1] * len(tenants)
    if weights:
        shares = [divmod(shared * weight, sum(weights)) for weight in weights]
        extra = shared - sum(share for share, _ in shares)
        ranked = sorted(enumerate(shares), key=lambda item: item[1][1], reverse=True)
        bonus = {index for index, _ in ranked[:extra]}
        for index, tenant in enumerate(tenants):
            tenant['allocated'] = shares[index][0] + int(index in bonus)
    unallocated = shared if not tenants else 0
    total = direct + shared
    budgets = [dict(row) for row in db.execute('SELECT * FROM budget ORDER BY scope,period')]
    root_daily = [b for b in budgets if '/' not in b['scope'] and len(b['period']) == 10]
    warnings = sum(b['ceiling'] > 0 and b['spent'] * 100 >= b['ceiling'] * settings.warning_pct
                   for b in budgets)
    budget_ok = all(b['held'] == 0 and 0 <= b['spent'] <= b['ceiling'] for b in budgets)
    budget_rollups = [sum(b['spent'] for b in budgets
                          if ('/' in b['scope']) == app and len(b['period']) == length)
                      for app in (False, True) for length in (7, 10)]
    reconciled = (all(sum(row['cost'] for row in group) == direct for group in allocations.values())
                  and all(spent == direct for spent in budget_rollups)
                  and sum(row['allocated'] for row in tenants) + unallocated + direct == total)
    examples = [dict(row) for row in db.execute("""
        SELECT o.*, coalesce(sum(a.cost),0) AS settled, o.reserved-coalesce(sum(a.cost),0) AS released
        FROM outcome o LEFT JOIN attempt_cost a ON a.request_id=o.id GROUP BY o.id
        ORDER BY (o.status='budget rejected') DESC, o.id LIMIT 8
    """)]
    model_times = sorted(row[0] for row in db.execute('SELECT sum(latency_ms) FROM attempt GROUP BY request_id'))
    timing.sort()
    return {
        **stats, 'count': count, 'successes': successes, 'passed': passed, 'budget_rejected': rejected,
        'policy_rejected': db.execute("SELECT count(*) FROM outcome WHERE status='policy rejected'").fetchone()[0],
        'duplicate_events': duplicates,
        'shared': shared, 'total': total, 'unallocated': unallocated,
        'per_request': ratio(total, count), 'per_success': ratio(total, successes),
        'per_pass': ratio(total, passed), 'quality_rate': ratio(passed, count),
        'retry_pct': ratio(stats['retry'], direct), 'fallback_pct': ratio(stats['fallback'], direct),
        'budget_utilization': ratio(direct, sum(b['ceiling'] for b in root_daily)),
        'projected_30d': ratio(total * 30, settings.days), 'warnings': warnings, 'budget_ok': budget_ok,
        'reconciled': reconciled, 'allocations': allocations, 'budgets': budgets, 'examples': examples,
        'simulated_p50_ms': percentile(model_times, 50),
        'elapsed_s': elapsed, 'throughput': count / elapsed,
        'gateway_ms': {str(p): percentile(timing, p) / 1_000_000 for p in (50, 95, 99)},
    }


def replay(settings, strategy):
    timing = []
    duplicates = 0
    with TemporaryDirectory(prefix='finops-') as directory:
        ledger = Ledger(str(Path(directory) / 'usage.sqlite'))
        try:
            # A run is isolated and ephemeral. Avoid fsync overhead per synthetic item.
            ledger.anchor.execute('PRAGMA journal_mode=WAL')
            start = perf_counter()
            for request in generate(settings):
                latency, replayed = process(ledger, request, settings, strategy)
                timing.append(latency)
                duplicates += replayed
            elapsed = perf_counter() - start
            with closing(ledger.connect()) as db:
                return summarize(db, settings, timing, duplicates, elapsed)
        finally:
            ledger.close()


@lru_cache(maxsize=1)
def historical_baseline():
    return replay(Settings(requests=360, seed=117, tenant_budget_cents=10000,
                           app_budget_cents=10000, complex_pct=40), 'cheapest')


def detect(result, baseline, settings):
    samples = [
        ('Token volume', result['tokens'], baseline['tokens'], 'tokens per submitted request', 'token-growth'),
        ('Retry frequency', result['retries'], baseline['retries'], 'retries per submitted request', 'retry-storm'),
        ('Fallback frequency', result['fallbacks'], baseline['fallbacks'], 'fallbacks per submitted request', 'fallback'),
        ('Tool frequency', result['tools'], baseline['tools'], 'tool calls per submitted request', 'tool-surge'),
    ]
    atlas = lambda report: next((row['cost'] for row in report['allocations']['tenant']
                                 if row['label'] == 'atlas'), 0)
    samples.append(('Atlas expenditure', atlas(result), atlas(baseline),
                    'nanodollars per submitted request', 'tenant-spike'))
    findings = []
    for label, current, previous, unit, fixture in samples:
        value = current / result['count']
        threshold = previous / baseline['count'] * settings.anomaly_multiplier
        findings.append({'label': label, 'value': value, 'threshold': threshold, 'unit': unit,
                         'detected': value > threshold, 'expected': settings.scenario == fixture})
    published_rates = Settings().pricing
    prices_changed = settings.pricing != published_rates or settings.scenario == 'price-change'
    findings.extend([
        {'label': 'Duplicate execution IDs', 'value': result['duplicate_events'], 'threshold': 0,
         'unit': 'events', 'detected': result['duplicate_events'] > 0, 'expected': settings.scenario == 'duplicate'},
        {'label': 'Price differs from catalog baseline', 'value': int(prices_changed), 'threshold': 0,
         'unit': 'catalog changes', 'detected': prices_changed,
         'expected': settings.scenario == 'price-change' or settings.pricing != published_rates},
    ])
    return findings
