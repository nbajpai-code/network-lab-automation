# Changelog

All notable changes to **network-lab-automation** are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-24

### Added
- **Automated Network Observability Stack:** Docker Compose topology integrating Grafana, Kibana/Elasticsearch, Logstash, and n8n workflow automation.
- **Validation CI & Healthcheck (`scripts/healthcheck.sh`):** Automated docker-compose, JSON/NDJSON dashboard, and shell syntax checks in GitHub Actions.
- **Governance & Release Automation:** Added `SECURITY.md`, `CHANGELOG.md`, `CONTRIBUTING.md`, and automated tag-triggered GitHub Releases.
