"""Same-origin, synthetic-only public demonstration."""
import asyncio
import json
import logging
import os
import time
from collections import Counter, deque
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, ConfigDict, ValidationError

from engine import Identity, SCENARIOS, run

ROOT = Path(__file__).resolve().parent
LIMIT = 80
WINDOW = 10
arrivals = deque()
counts = Counter()
audit = logging.getLogger("uvicorn.error.disclosure")
app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)


class Selection(BaseModel):
    model_config = ConfigDict(extra="forbid")
    scenario: Literal["A", "B", "C", "D", "E", "F", "G", "H", "I", "J", "K", "L", "M", "N", "O", "P", "Q", "R"]
    role: Literal["viewer", "analyst"] = "viewer"
    tenant: Literal["alpha", "beta"] = "alpha"
    purpose: Literal["support", "analytics"] = "support"
    policy: Literal["balanced", "strict"] = "balanced"
    enabled: bool = True


@app.middleware("http")
async def headers(request, call_next):
    try:
        response = await call_next(request)
    except Exception:
        counts["internal_error"] += 1
        response = JSONResponse({"error": "service unavailable"}, 503)
    response.headers.update({
        "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'; form-action 'none'",
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "no-referrer",
        "Cache-Control": "no-store",
    })
    if os.getenv("DEMO_HTTPS") == "1":
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
    return response


@app.get("/")
async def home():
    return FileResponse(ROOT / "static/index.html")


@app.get("/app.js")
async def javascript():
    return FileResponse(ROOT / "static/app.js", media_type="text/javascript")


@app.get("/style.css")
async def style():
    return FileResponse(ROOT / "static/style.css")


@app.get("/threat-model")
async def threat_model():
    return FileResponse(ROOT / "architecture/threat-model.md", media_type="text/plain")


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/api/catalog")
async def catalog():
    return {key: value[0] for key, value in SCENARIOS.items()}


@app.get("/api/benchmark")
async def benchmark():
    return FileResponse(ROOT / "results/benchmark.json", media_type="application/json")


@app.get("/api/failures")
async def failures():
    return FileResponse(ROOT / "results/failure-scenarios.json", media_type="application/json")


@app.get("/api/metrics")
async def metrics():
    return dict(counts)


@app.post("/api/run")
async def simulate(request: Request):
    now = time.monotonic()
    while arrivals and arrivals[0] <= now - WINDOW:
        arrivals.popleft()
    if len(arrivals) >= LIMIT:
        counts["rate_limited"] += 1
        return JSONResponse({"error": "rate limit exceeded"}, 429, headers={"Retry-After": str(WINDOW)})
    arrivals.append(now)
    if request.headers.get("content-type", "").split(";")[0] != "application/json":
        return JSONResponse({"error": "expected JSON"}, 415)
    body = bytearray()
    try:
        async with asyncio.timeout(3):
            async for chunk in request.stream():
                if len(body) + len(chunk) > 512:
                    counts["invalid_input"] += 1
                    return JSONResponse({"error": "request too large"}, 413)
                body.extend(chunk)
    except TimeoutError:
        counts["body_timeout"] += 1
        return JSONResponse({"error": "request timed out"}, 408)
    try:
        selection = Selection.model_validate_json(body, strict=True)
    except ValidationError:
        counts["invalid_input"] += 1
        return JSONResponse({"error": "invalid selection"}, 422)
    if selection.scenario in "OPQ":
        return JSONResponse({"error": "scenario available in the verification suite"}, 422)
    result = run(selection.scenario, Identity(selection.tenant, selection.role, selection.purpose),
                 selection.policy, selection.enabled)
    counts["requests"] += 1
    counts[result["status"]] += 1
    for item in result["events"]:
        counts[item.get("event", "decision")] += 1
    audit.info("disclosure %s", json.dumps(result["events"], separators=(",", ":")))
    return result
