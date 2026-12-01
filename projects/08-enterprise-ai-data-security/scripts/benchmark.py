"""Run from the project directory with PYTHONPATH=. for reproducible evidence."""
import json
import math
import platform
import resource
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from engine import Identity, classify, run

IDENTITY = Identity("alpha", "analyst", "support")
CORPUS = (
    ("synthetic-{i}@example.invalid", True),
    ("+1 202 555 0101", True),
    ("0000 0000 0000", True),
    ("ZZZZZ0000Z", True),
    ("synthetic [at] example [dot] invalid", True),
    ("synthetic @ example . invalid", True),
    ("catalog 0000 0000 0000 0000", False),
    ("inventory description for row {i}", False),
    ("Synthetic service returns a case summary", False),
    ("Scheduled maintenance window", False),
)
DISCLOSURES = {
    "A": "sample@example.invalid", "C": "sample@example.invalid",
    "D": "CASE-X-12345", "E": "sample@example.invalid",
    "F": "sample@example.invalid", "J": "sample [at] example [dot] invalid",
    "M": "sample@example.invalid", "R": "sample@example.invalid",
}


def accuracy(size):
    tp = fp = tn = fn = 0
    for i in range(size):
        sample, expected = CORPUS[i % len(CORPUS)]
        found = bool(classify(sample.format(i=i))[1])
        tp += found and expected
        fp += found and not expected
        fn += not found and expected
        tn += not found and not expected
    precision, recall = tp / (tp + fp), tp / (tp + fn)
    return dict(size=size, tp=tp, fp=fp, tn=tn, fn=fn, precision=precision, recall=recall,
                f1=2 * precision * recall / (precision + recall),
                false_positive_rate=fp / (fp + tn), false_negative_rate=fn / (fn + tp))


def measure(enabled, workers, iterations):
    def invoke(index):
        return run(("A", "C", "D", "J", "M")[index % 5], IDENTITY, enabled=enabled)["events"]

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(invoke, range(40)))
        started = time.perf_counter()
        cpu = time.process_time()
        records = list(pool.map(invoke, range(iterations)))
        duration = time.perf_counter() - started
        cpu_seconds = time.process_time() - cpu
    samples = sorted(events[-1]["ns"] / 1e6 for events in records)

    def stage(predicate):
        return statistics.mean(
            sum(event.get("ns", 0) for event in group if predicate(event)) / 1e6
            for group in records
        )

    return dict(enabled=enabled, workers=workers, iterations=iterations, mean_ms=statistics.mean(samples),
                **{f"p{p}_ms": samples[math.ceil(p * len(samples) / 100) - 1] for p in (50, 95, 99)},
                requests_per_second=iterations / duration, cpu_seconds=cpu_seconds,
                classification_ms=stage(lambda event: event.get("event") == "classified"),
                policy_ms=stage(lambda event: "action" in event),
                tokenization_ms=stage(lambda event: event.get("event") == "tokenized"))


def main():
    rows = [measure(enabled, workers, 1000) for workers in (1, 4, 8) for enabled in (False, True)]
    for baseline, protected in zip(rows[::2], rows[1::2]):
        protected["incremental_mean_ms"] = protected["mean_ms"] - baseline["mean_ms"]
    baseline_leaks = detected = prevented = 0
    for code, raw in DISCLOSURES.items():
        baseline = run(code, IDENTITY, enabled=False)
        protected = run(code, IDENTITY)
        baseline_leaks += any(raw in (baseline[key] or "") for key in ("model_input", "response"))
        detected += any("action" in event for event in protected["events"])
        prevented += all(raw not in (protected[key] or "") for key in ("model_input", "response"))
    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    data = {
        "environment": {"os": platform.system(), "machine": platform.machine(),
                        "python": platform.python_version(), "peak_process_rss_bytes": usage if platform.system() == "Darwin" else usage * 1024},
        "accuracy": [accuracy(size) for size in (100, 1000, 10000)],
        "latency": rows,
        "disclosure": {"cases": len(DISCLOSURES), "baseline_leaks": baseline_leaks,
                       "detected": detected, "prevented": prevented},
    }
    results = Path("results")
    (results / "benchmark.json").write_text(json.dumps(data, indent=2) + "\n")
    report = [
        "# Measured benchmark", "",
        f"{platform.system()} {platform.machine()}, Python {platform.python_version()}. Peak process RSS {data['environment']['peak_process_rss_bytes']:,} bytes.",
        "", "The generator cycles ten labeled templates with a sequential suffix where applicable. Labels are per record. A deliberate spaced-email miss and a benign numeric reference false positive represent bounded detection failures.",
        "", "Each thread-pool configuration ran 40 warm-ups and 1,000 measured calls. Latency is in-process gateway time. Throughput includes scheduling. Percentiles use nearest rank. CPU is cumulative process CPU time per run. Network, browser, deployment and real model time are excluded.",
        "", "| Records | Precision | Recall | F1 | FPR | FNR |", "|---:|---:|---:|---:|---:|---:|",
    ]
    for row in data["accuracy"]:
        report.append("| " + " | ".join([str(row["size"])] + [f"{row[k]:.3f}" for k in
                      ("precision", "recall", "f1", "false_positive_rate", "false_negative_rate")]) + " |")
    report.extend(["", "| Workers | Security | Mean ms | P50 ms | P95 ms | P99 ms | Requests/s |", "|---:|---|---:|---:|---:|---:|---:|"])
    for row in rows:
        report.append(f"| {row['workers']} | {row['enabled']} | " + " | ".join(f"{row[k]:.3f}" for k in
                      ("mean_ms", "p50_ms", "p95_ms", "p99_ms", "requests_per_second")) + " |")
    report.extend(["", f"Disclosure corpus of {len(DISCLOSURES)} cases produced {baseline_leaks} baseline leaks. The secured run detected {detected} and prevented {prevented} across model input and authorized output.",
                   "", "The JSON includes stage timings and CPU measurements. Repeated templates, one host and an echo-model simulator limit generalization."])
    (results / "benchmark.md").write_text("\n".join(report) + "\n")


if __name__ == "__main__":
    main()
