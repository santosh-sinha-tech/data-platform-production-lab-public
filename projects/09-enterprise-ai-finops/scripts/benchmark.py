"""Record reproducible benchmark samples and per-strategy summary."""
import argparse
import json
import platform
import resource
import statistics
# Fresh benchmark workers execute a fixed local Python module.
import subprocess  # nosec B404
import sys
from pathlib import Path

from finops.report import replay
from finops.workload import STRATEGIES, Settings

METRICS = (
    'count', 'total', 'direct', 'shared', 'per_pass', 'quality_rate', 'retry', 'fallback',
    'budget_rejected', 'budget_ok', 'reconciled', 'duplicate_events', 'attempts',
    'elapsed_s', 'throughput', 'gateway_ms', 'simulated_p50_ms',
)
WARMUP = 100


def sample(count, strategy, seed):
    replay(Settings(requests=WARMUP, seed=seed), strategy)
    report = replay(Settings(requests=count, seed=seed, scenario='duplicate',
                             tenant_budget_cents=100_000, app_budget_cents=40_000), strategy)
    if not (report['budget_ok'] and report['reconciled'] and report['duplicate_events']):
        raise SystemExit('Benchmark invariant failed')
    scale = (1024 * 1024) if sys.platform == 'darwin' else 1024
    return {**{metric: report[metric] for metric in METRICS}, 'strategy': strategy,
            'rss_mib': resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / scale}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--counts', nargs='+', type=int, default=[1000, 10000, 100000])
    parser.add_argument('--repeats', type=int, default=2)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--hardware', default='Unspecified CPU')
    parser.add_argument('--worker', choices=STRATEGIES)
    parser.add_argument('--output', type=Path, default=Path('results/benchmark.json'))
    args = parser.parse_args()
    if args.worker:
        print(json.dumps(sample(args.counts[0], args.worker, args.seed)))
        return

    samples, summary = [], []
    for count in args.counts:
        for strategy in STRATEGIES:
            series = []
            for _ in range(args.repeats):
                raw = subprocess.check_output([
                    sys.executable, '-m', 'scripts.benchmark', '--worker', strategy,
                    '--counts', str(count), '--seed', str(args.seed),
                ], text=True)  # nosec B603
                row = json.loads(raw)
                series.append(row)
                print(f"{count:>6} {strategy:<14} {row['throughput']:8.0f} requests/s", flush=True)
            samples.extend(series)
            throughputs = [row['throughput'] for row in series]
            summary.append({
                'count': count, 'strategy': strategy, 'repeats': args.repeats,
                'throughput': [min(throughputs), max(throughputs)],
                'gateway_ms': [statistics.median(row['gateway_ms'][p] for row in series)
                               for p in ('50', '95', '99')],
                'rss_mib': max(row['rss_mib'] for row in series),
            })
    args.output.write_text(json.dumps({
        'method': 'Fresh process per run; 100-request warmup; gateway includes SQLite reservation and settlement; report aggregation excluded.',
        'seed': args.seed, 'warmup': WARMUP, 'system': platform.system(),
        'os_version': platform.mac_ver()[0] or platform.release(), 'machine': platform.machine(),
        'python': platform.python_version(), 'hardware': args.hardware, 'samples': samples, 'summary': summary,
    }, indent=2) + '\n')


if __name__ == '__main__':
    main()
