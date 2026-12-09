"""Generate checked-in economic and accounting reports from executed fixtures."""
from pathlib import Path

from finops.report import detect, historical_baseline, replay
from finops.workload import STRATEGIES, Settings

RESULTS = Path('results')


def usd(value):
    return f'${value / 1e9:,.6f}' if value is not None else 'undefined'


def main():
    cases = [
        ('Default scenario', Settings()),
        ('Complex workload with tight latency', Settings(complex_pct=100, latency_ms=800)),
        ('Budget pressure across a month boundary',
         Settings(days=35, requests=1000, tenant_budget_cents=20, app_budget_cents=5)),
    ]
    routing = ['# Routing comparison', '',
               'Seed 42. Dollar values use synthetic rates and include shared spend. Quality pass is measured per submitted logical request.', '']
    normal = None
    for title, settings in cases:
        rows = {strategy: replay(settings, strategy) for strategy in STRATEGIES}
        if normal is None:
            normal = rows
        routing.extend([f'## {title}', '', '| Strategy | Spend | Passing | Cost per pass | Budget rejected | Policy rejected | Model p50 |',
                        '| --- | ---: | ---: | ---: | ---: | ---: | ---: |'])
        for name, row in rows.items():
            routing.append(f"| {name} | {usd(row['total'])} | {row['passed']}/{row['count']} ({row['quality_rate']:.1%}) "
                           f"| {usd(row['per_pass'])} | {row['budget_rejected']} | {row['policy_rejected']} "
                           f"| {row['simulated_p50_ms'] or 'undefined'} |")
        routing.append('')
    routing.extend([
        'The complex, tight-latency case can prevent Strategy C from finding an eligible model.',
        'A lower total bill in that case can accompany zero quality-passing outcomes. The same input requests were offered to each strategy.',
        'Fixed premium always sends to premium. Cheapest eligible applies the latency constraint to its initial model only.',
    ])
    (RESULTS / 'routing-comparison.md').write_text('\n'.join(routing) + '\n')
    reconciliation = ['# Cost reconciliation', '',
                      'Default scenario. Values are exact integer nanodollars. Each dimension is a separate view of the same direct ledger.',
                      '', '| Strategy | Ledger direct | Tenant | Application | Workflow | Model | Budget rollups | Shared | Total |',
                      '| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: |']
    for name, row in normal.items():
        rollups = ' | '.join(str(sum(group['cost'] for group in row['allocations'][dimension]))
                             for dimension in ('tenant', 'app', 'workflow', 'model'))
        reconciliation.append(f"| {name} | {row['direct']} | {rollups} | "
                              f"{'match' if row['reconciled'] else 'mismatch'} | {row['shared']} | {row['total']} |")
    reconciliation.extend(['', 'Reconciliation also compares each of four independently accumulated budget rollups with direct spend. '
                           'Shared cost is allocated by active tenant, using equal or direct-spend weights and integer remainder assignment. '
                           'With no executed requests it stays unallocated. The mismatch test changes a budget total by one nanodollar and detects the discrepancy.'])
    (RESULTS / 'cost-reconciliation.md').write_text('\n'.join(reconciliation) + '\n')

    anomalies = ['# Labeled anomaly fixtures', '', 'Cheapest eligible strategy. Seed 42, 360 requests, ample budgets, 1.3× threshold, historical seed 117.',
                 'Published default multiplier is 1.8×. This fixture suite explicitly uses 1.3×.',
                 '', '| Fixture | Expected alert | Actual alerts | False positives | False negatives | Spend delta |',
                 '| --- | --- | --- | ---: | ---: | ---: |']
    clean = Settings(requests=360, tenant_budget_cents=10000, app_budget_cents=10000, anomaly_multiplier=1.3)
    baseline = historical_baseline()
    clean_report = replay(clean, 'cheapest')
    for scenario in ('normal', 'duplicate', 'token-growth', 'retry-storm', 'fallback', 'tool-surge', 'tenant-spike', 'price-change'):
        settings = clean.model_copy(update={'scenario': scenario})
        report = replay(settings, 'cheapest')
        findings = detect(report, baseline, settings)
        expected = ', '.join(row['label'] for row in findings if row['expected']) or 'None'
        flagged = ', '.join(row['label'] for row in findings if row['detected']) or 'None'
        false_positives = sum(row['detected'] and not row['expected'] for row in findings)
        false_negatives = sum(row['expected'] and not row['detected'] for row in findings)
        anomalies.append(f"| {scenario} | {expected} | {flagged} | {false_positives} | {false_negatives} "
                         f"| {usd(report['total'] - clean_report['total'])} |")
    (RESULTS / 'anomalies.md').write_text('\n'.join(anomalies) + '\n')


if __name__ == '__main__':
    main()
