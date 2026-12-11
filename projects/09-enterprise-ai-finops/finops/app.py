"""Unauthenticated sandbox. Each bounded run has its own synthetic ledger."""
import asyncio
import logging
import time
from collections import OrderedDict
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import ValidationError
from starlette.concurrency import run_in_threadpool

from .report import detect, historical_baseline, replay
from .workload import STRATEGIES, Settings

ROOT = Path(__file__).resolve().parents[1]
app = FastAPI(title='ElevateMantra FinOps Lab', docs_url=None, redoc_url=None, openapi_url=None)
logger = logging.getLogger(__name__)
window = OrderedDict()
slots = asyncio.Semaphore(2)
MAX_BYTES = 4096
MAX_REQUESTS = 1000


@app.middleware('http')
async def secure(request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        logger.exception('Simulation or HTTP processing failed')
        response = JSONResponse({'detail': 'The lab could not complete this request.'}, 500)
    response.headers.update({
        'Content-Security-Policy': "default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'self'",
        'X-Content-Type-Options': 'nosniff',
        'X-Frame-Options': 'DENY',
        'Referrer-Policy': 'no-referrer',
        'Permissions-Policy': 'camera=(), microphone=(), geolocation=()',
        'Strict-Transport-Security': 'max-age=31536000',
        'Cache-Control': 'no-store',
    })
    return response


@app.get('/health')
def health():
    return {'status': 'ok'}


@app.get('/')
def home():
    return FileResponse(ROOT / 'static/index.html')


@app.get('/assets/{filename}')
def asset(filename: str):
    if filename in ('style.css', 'lab.js', 'brand-icon.png'):
        return FileResponse(ROOT / 'static' / filename)
    return JSONResponse({'detail': 'Asset not found.'}, 404)


@app.get('/api/benchmarks')
def benchmarks():
    path = ROOT / 'results/benchmark.json'
    if path.is_file():
        return FileResponse(path, media_type='application/json')
    return JSONResponse({'detail': 'Benchmark evidence is unavailable.'}, 404)


def admitted(client, now):
    while window and next(iter(window.values()))[0] + 60 <= now:
        window.popitem(last=False)
    first, count = window.get(client, (now, 0))
    if count >= 20 or (client not in window and len(window) >= 4096):
        return False
    window[client] = (first, count + 1)
    return True


def run(settings):
    results = {strategy: replay(settings, strategy) for strategy in STRATEGIES}
    findings = detect(results['cheapest'], historical_baseline(), settings)
    if settings.scenario != 'normal':
        counterfactual = replay(settings.model_copy(update={'scenario': 'normal'}), 'cheapest')
        delta = results['cheapest']['total'] - counterfactual['total']
    else:
        delta = 0
    return {'strategies': results, 'anomalies': findings, 'scenario_delta': delta,
            'scenario': settings.scenario, 'seed': settings.seed}


@app.post('/api/run')
async def scenario(request: Request):
    # Behind a reverse proxy, configure trusted proxy IPs before enabling forwarded IPs.
    client = request.client.host if request.client else 'unknown'
    if not admitted(client, time.monotonic()):
        return JSONResponse({'detail': 'Rate limit reached. Try again in a minute.'}, 429,
                            headers={'Retry-After': '60'})
    if request.headers.get('content-type', '').split(';', 1)[0].strip() != 'application/json':
        return JSONResponse({'detail': 'Expected a JSON request.'}, 415)
    body = bytearray()
    try:
        async with asyncio.timeout(5):
            async for chunk in request.stream():
                if len(body) + len(chunk) > MAX_BYTES:
                    return JSONResponse({'detail': 'Request body is too large.'}, 413)
                body.extend(chunk)
    except TimeoutError:
        return JSONResponse({'detail': 'Request body timed out.'}, 408)
    try:
        settings = Settings.model_validate_json(body)
    except ValidationError:
        return JSONResponse({'detail': 'Invalid scenario settings.'}, 422)
    if settings.requests > MAX_REQUESTS:
        return JSONResponse({'detail': 'Use at most 1,000 requests per interactive run.'}, 422)
    if slots.locked():
        return JSONResponse({'detail': 'The lab is busy. Try again shortly.'}, 503,
                            headers={'Retry-After': '2'})
    async with slots:
        return await run_in_threadpool(run, settings)
