FROM python:3.13-alpine@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /app
COPY requirements.txt .
RUN apk upgrade --no-cache && pip install --no-cache-dir -r requirements.txt && pip uninstall -y pip
COPY app.py engine.py ./
COPY static/ static/
COPY results/benchmark.md results/
RUN python -c 'import app,json; open("reports.json","w").write(json.dumps(app.reports))'
COPY serve.py .
RUN apk add --no-network musl libssl3 libcrypto3 zlib libffi libbz2 xz-libs && apk del --no-network --no-scripts --purge .python-rundeps alpine-baselayout ca-certificates busybox busybox-binsh ssl_client sqlite-libs
USER 10001:10001
EXPOSE 8000
CMD ["python","serve.py"]
