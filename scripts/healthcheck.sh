#!/usr/bin/env bash
set -euo pipefail

# Validate network-lab-automation static configuration artifacts
echo "[healthcheck] Checking docker-compose.yml presence..."
test -f docker-compose.yml

echo "[healthcheck] Validating JSON and NDJSON dashboards..."
python3 - <<'PY'
import glob, json, pathlib

for path in sorted(glob.glob("**/*.json", recursive=True)):
    json.loads(pathlib.Path(path).read_text(encoding="utf-8"))

for path in sorted(glob.glob("**/*.ndjson", recursive=True)):
    for lineno, line in enumerate(pathlib.Path(path).read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            json.loads(line)
print("All JSON/NDJSON dashboards valid.")
PY

echo "[healthcheck] Running Cisco syslog & Grok pattern validator..."
python3 scripts/syslog_validator.py >/dev/null

echo "[healthcheck] Running Grafana/Kibana/n8n observability schema auditor..."
python3 scripts/dashboard_audit.py >/dev/null

echo "[healthcheck] Static validation passed."
