"""Passive end-to-end smoke test for a trusted deployment URL."""
import http.client
import json
import sys
from urllib.parse import urlsplit


def require(condition, description):
    if not condition:
        raise SystemExit("Smoke failed: " + description)


def smoke(target):
    url = urlsplit(target)
    if url.scheme == "https":
        connection = http.client.HTTPSConnection(url.hostname, url.port, timeout=75)
    elif url.scheme == "http" and url.hostname == "127.0.0.1":
        connection = http.client.HTTPConnection(url.hostname, url.port, timeout=10)
    else:
        raise SystemExit("Provide an HTTPS deployment URL or local loopback URL")

    def get(path):
        connection.request("GET", path)
        result = connection.getresponse()
        require(result.status == 200, "HTTP 200 for " + path)
        require("frame-ancestors 'none'" in result.getheader("Content-Security-Policy", ""), "frame protection")
        if url.scheme == "https":
            require(result.getheader("Strict-Transport-Security"), "HTTPS strict transport header")
        return result.read()

    try:
        require(b"ElevateMantra" in get("/"), "branding")
        require(b"/api/run" in get("/app.js"), "frontend API integration")
        require(b"--navy" in get("/style.css"), "stylesheet")
        require(json.loads(get("/health"))["status"] == "ok", "health")
        require(json.loads(get("/api/benchmark"))["accuracy"], "benchmark evidence")
        require(len(json.loads(get("/api/failures"))) == 18, "failure evidence")
        for code in ("B", "G", "J", "M"):
            connection.request("POST", "/api/run", json.dumps({"scenario": code}), {"Content-Type": "application/json"})
            response = connection.getresponse()
            require(response.status == 200, "scenario " + code)
            item = json.loads(response.read())
            protected = "[REDACTED]" in item["response"] if code in "JM" else item["status"] == "blocked"
            require(protected, "disclosure enforcement for " + code)
    finally:
        connection.close()
    print("HTTP deployment smoke passed")


if __name__ == "__main__":
    smoke(sys.argv[1])
