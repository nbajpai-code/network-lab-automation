# Contributing to `network-lab-automation`

Contributions are welcome — including new Logstash vendor Grok patterns (Juniper, Arista, Palo Alto, Fortinet), Grafana/Kibana dashboards, n8n alert workflows, and test scripts.

## Development Workflow

1. Fork and create a feature branch (`git checkout -b feat/add-arista-patterns`).
2. Validate your changes locally before opening a Pull Request:
   ```bash
   docker compose config --quiet
   bash -n tests/scripts/verify-setup.sh tests/scripts/send-test-logs.sh
   ```
3. Ensure all JSON dashboards and n8n workflow exports are valid JSON without hardcoded secrets or webhook URLs.
4. Open a Pull Request describing your changes and how you tested them.
