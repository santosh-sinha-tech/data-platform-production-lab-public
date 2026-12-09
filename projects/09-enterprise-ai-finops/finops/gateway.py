"""Plan attempts from estimates, then execute and evaluate the synthetic outcome."""
from dataclasses import replace
from random import Random
from time import perf_counter_ns

from .ledger import Attempt
from .workload import PROFILES


def quote(request, settings, model):
    rates = getattr(settings.pricing, model)
    price_factor = 3 if settings.scenario == 'price-change' and request.affected else 1
    model_cost = price_factor * (
        (request.input - request.cached) * rates.input + request.cached * rates.cached
        + request.output * rates.output
    )
    return model_cost, request.tools * request.tool_unit, request.retrieval


def expected_quality(request, model):
    profile = PROFILES[model]
    return profile.complex_quality if request.complex else profile.simple_quality


def latency(request, model):
    return PROFILES[model].latency * (2 if request.complex else 1)


def choose(request, settings, strategy, available):
    costs = {model: sum(quote(request, settings, model)) for model in PROFILES}
    fallback = 'premium'
    if strategy == 'premium':
        return ('premium', 'premium')
    if strategy == 'cheapest':
        eligible = [model for model in PROFILES if latency(request, model) <= settings.latency_ms]
        if not eligible:
            return ()
        first = min(eligible, key=costs.__getitem__)
        return (first, first, fallback)
    candidates = []
    for model in PROFILES:
        estimate = expected_quality(request, model)
        if estimate < settings.quality or latency(request, model) > settings.latency_ms:
            continue
        for second in (fallback, model):
            if (latency(request, model) + latency(request, second) <= settings.latency_ms
                    and expected_quality(request, second) >= settings.quality
                    and costs[model] + costs[second] <= available):
                probability = max(PROFILES[model].failure_pct, 18 if estimate - settings.quality < 8 else 5)
                candidates.append((100 * costs[model] + probability * costs[second], (model, second)))
                break
        else:
            # Add a single attempt only when a bounded recovery plan cannot fit.
            if costs[model] <= available:
                candidates.append((125 * costs[model], (model,)))
    if candidates:
        return min(candidates)[1]
    if any(expected_quality(request, model) >= settings.quality
           and latency(request, model) <= settings.latency_ms for model in PROFILES):
        return None
    return ()


def execute(request, settings, model, index, previous):
    start = perf_counter_ns()
    # Common random numbers across strategies that reach the same attempt and model.
    seed = (settings.seed << 40) + request.id * 64 + index * 8 + tuple(PROFILES).index(model)
    # Reproducible model simulation uses a seeded random sequence.
    rng = Random(seed)  # nosec B311
    failed = rng.randrange(100) < PROFILES[model].failure_pct
    quality = max(0, min(100, expected_quality(request, model) + rng.randint(-13, 13)))
    flag = settings.scenario if request.affected else 'normal'
    failed |= flag in ('model-failure', 'retry-storm') or (flag == 'fallback' and index < 2)
    status = 'model failed' if failed else 'completed'
    if flag == 'evaluation-failure' and not failed:
        status = 'evaluation failed'
    if flag == 'partial-workflow' and request.tools and not failed:
        status = 'tool failed'
    passed = status == 'completed' and quality >= settings.quality
    return Attempt(request.id, index, model, request.input, request.output, request.cached,
                   request.tools, *quote_event(request, settings, model),
                   status, quality if status == 'completed' else None, passed,
                   latency(request, model), perf_counter_ns() - start,
                   index > 0, index > 0 and model != previous, request.timestamp)


def quote_event(request, settings, model):
    model_cost, tool, retrieval = quote(request, settings, model)
    return tool, retrieval, model_cost


def process(ledger, request, settings, strategy):
    start = perf_counter_ns()
    plan = choose(request, settings, strategy, ledger.remaining(request, settings))
    if plan is None:
        ledger.reject(request, settings, 'budget rejected')
        return perf_counter_ns() - start, 0
    if not plan:
        ledger.reject(request, settings, 'policy rejected')
        return perf_counter_ns() - start, 0
    ceiling = sum(sum(quote(request, settings, model)) for model in plan)
    if ledger.reserve(request, settings, ceiling) != 'reserved':
        return perf_counter_ns() - start, 0
    attempts = []
    previous = None
    for index, model in enumerate(plan):
        event = execute(request, settings, model, index, previous)
        if strategy == 'quality-aware' and sum(a.latency_ms for a in attempts) + event.latency_ms > settings.latency_ms:
            raise RuntimeError('simulated latency exceeds quality-aware plan')
        attempts.append(event)
        previous = model
        if event.passed:
            break
    last = attempts[-1]
    attempts[-1] = replace(last, gateway_ns=perf_counter_ns() - start)
    duplicates = int(settings.scenario == 'duplicate' and request.affected)
    ledger.settle(request, settings, attempts + attempts[:duplicates], last.status, last.passed)
    return perf_counter_ns() - start, duplicates
