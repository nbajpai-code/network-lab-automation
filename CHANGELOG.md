# Changelog

All notable changes to **network-lab-automation** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.1.0] - 2026-12-25

### Added
- **Cisco IOS/NX-OS Syslog Parser & n8n Severity Router (`scripts/syslog_validator.py`, #7):** Validates `logstash/patterns/cisco-patterns`, parses Cisco syslog events into n8n-compatible JSON envelopes, and verifies `HIGH`/`MEDIUM`/`INFO` webhook routing.
- **Grafana, Kibana & n8n Observability Schema Auditor (`scripts/dashboard_audit.py`, #8):** Audits Grafana dashboard panel IDs/structure, Kibana NDJSON records, and n8n workflow triggers/connection targets with a SHA-256 integrity digest.
- **Automated Pytest, Ruff & Bandit CI Gates (`.github/workflows/ci.yml`, `scripts/healthcheck.sh`):** Wired syslog validator, dashboard schema auditor, Ruff, Bandit SAST, and pytest suite directly into CI and release verification.

## [1.0.0] - 2026-12-24

### Added
- **Automated Network Observability Stack:** Docker Compose topology integrating Grafana, Kibana/Elasticsearch, Logstash, and n8n workflow automation.
- **Validation CI & Healthcheck (`scripts/healthcheck.sh`):** Automated docker-compose, JSON/NDJSON dashboard, and shell syntax checks in GitHub Actions.
- **Governance & Release Automation:** Added `SECURITY.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, and automated tag-triggered GitHub Releases.
