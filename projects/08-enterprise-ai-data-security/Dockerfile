FROM python:3.13-alpine@sha256:9ef1a599f863231c3d91e941389bfdc4a2d6070557243d54df1a4e57015b960e
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN apk upgrade --no-cache && apk add --no-cache 'libcrypto3>=3.5.9-r2' 'libssl3>=3.5.9-r2' && pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip
COPY app.py engine.py ./
COPY static/ static/
COPY architecture/threat-model.md architecture/
COPY results/benchmark.json results/failure-scenarios.json results/
USER 10001:10001
EXPOSE 8000
CMD ["sh", "-c", "exec uvicorn app:app --host 0.0.0.0 --port \"${PORT:-8000}\" --no-access-log --no-proxy-headers --no-server-header --limit-concurrency 32"]
