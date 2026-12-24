# Security Policy

## Reporting a Vulnerability

Please do not open public issues for security vulnerabilities. Report suspected security issues privately via **Security → Advisories** on [`nbajpai-code/network-lab-automation`](https://github.com/nbajpai-code/network-lab-automation/security).

## Operational Hardening Notes
- Never commit live SNMP community strings, Grafana admin passwords, or Elasticsearch API keys; always supply credentials via local `.env` files ignored by Git.
- Bind lab services to loopback or isolated private VLANs in non-production environments.
