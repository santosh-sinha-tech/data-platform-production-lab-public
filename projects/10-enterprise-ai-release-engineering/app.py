import time
from fastapi import FastAPI, Request
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
import json
from pathlib import Path

app = FastAPI(openapi_url=None,docs_url=None,redoc_url=None)
if Path('reports.json').exists():
    reports = json.loads(Path('reports.json').read_text())
else:
    from engine import PROFILES, run, Ledger
    ledger = Ledger()
    reports = {key:run(key,ledger) for key in PROFILES}
hits = []
app.mount('/static',StaticFiles(directory='static'))


@app.middleware('http')
async def protect(request: Request, call_next):
    h = request.headers
    now = time.monotonic()
    hits[:] = [t for t in hits if now-t<10]
    if h.get('content-length','0')!='0' or 'transfer-encoding' in h or len(request.url.path)>128:
        response = Response(status_code=413)
    elif request.method!='GET' or request.url.query or h.get('sec-fetch-site','none') not in ('none','same-origin') or h.get('origin',str(request.base_url).rstrip('/'))!=str(request.base_url).rstrip('/'):
        response = Response(status_code=403)
    elif len(hits)>=300 and request.url.path!='/health':
        response = Response(status_code=429)
    else:
        if request.url.path!='/health':
            hits.append(now)
        try:
            response = await call_next(request)
        except Exception:
            response = Response(status_code=500)
    response.headers.update({'Content-Security-Policy':"default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; form-action 'none'",
                             'X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer',
                             'Cache-Control':'no-store','Cross-Origin-Resource-Policy':'same-origin',
                             'Strict-Transport-Security':'max-age=31536000'})
    return response


@app.get('/')
def home():
    return FileResponse('static/index.html')


@app.get('/health')
def health():
    return {'ready':True}


@app.get('/benchmark')
def benchmark():
    return FileResponse('results/benchmark.md',media_type='text/plain')


@app.get('/case/{key}')
def report(key:str):
    return reports.get(key,Response(status_code=404))
