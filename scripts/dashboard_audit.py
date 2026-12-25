#!/usr/bin/env python3
"""
Grafana, Kibana & n8n Observability Artifact Schema Auditor (v1.1.0).

Validates structural integrity across all observability dashboards and SOAR
alert workflows with zero external dependencies:
- Grafana JSON dashboards: title, panels list, unique panel IDs
- Kibana NDJSON exports: line-by-line JSON & object schema checks
- n8n workflow JSONs: name, nodes, webhook trigger, connection target integrity
Produces a SHA-256 signed integrity report.
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path
import sys
from typing import Any, Dict, List, Sequence


@dataclass(frozen=True)
class AuditError:
    artifact: str
    category: str  # grafana | kibana | n8n
    message: str


def audit_grafana_dashboard(path: Path) -> Dict[str, Any]:
    errors: List[AuditError] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "file": str(path),
            "panel_count": 0,
            "errors": [asdict(AuditError(str(path), "grafana", f"Invalid JSON: {exc}"))],
        }

    # Support both wrapped {"dashboard": {...}} and direct dashboard object
    dash = data.get("dashboard") if isinstance(data.get("dashboard"), dict) else data
    if not dash.get("title"):
        errors.append(AuditError(str(path), "grafana", "Missing dashboard 'title'."))

    panels = dash.get("panels")
    if not isinstance(panels, list) or not panels:
        errors.append(AuditError(str(path), "grafana", "Missing or empty 'panels' array."))
        panel_count = 0
    else:
        panel_count = len(panels)
        seen_ids = set()
        for idx, p in enumerate(panels):
            pid = p.get("id")
            if pid is None:
                errors.append(AuditError(str(path), "grafana", f"Panel #{idx} missing 'id'."))
            elif pid in seen_ids:
                errors.append(AuditError(str(path), "grafana", f"Duplicate panel id={pid}."))
            else:
                seen_ids.add(pid)

    return {"file": str(path), "title": dash.get("title"), "panel_count": panel_count, "errors": [asdict(e) for e in errors]}


def audit_n8n_workflow(path: Path) -> Dict[str, Any]:
    errors: List[AuditError] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        return {
            "file": str(path),
            "node_count": 0,
            "errors": [asdict(AuditError(str(path), "n8n", f"Invalid JSON: {exc}"))],
        }

    if not data.get("name"):
        errors.append(AuditError(str(path), "n8n", "Workflow missing 'name'."))
    nodes = data.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        errors.append(AuditError(str(path), "n8n", "Workflow missing or empty 'nodes' list."))
        return {"file": str(path), "node_count": 0, "errors": [asdict(e) for e in errors]}

    node_names = {str(n.get("name", "")) for n in nodes if n.get("name")}
    has_webhook = any("webhook" in str(n.get("type", "")).lower() for n in nodes)
    if not has_webhook:
        errors.append(AuditError(str(path), "n8n", "Workflow lacks a webhook trigger node."))

    conns = data.get("connections") or {}
    if isinstance(conns, dict):
        for src_name, branches in conns.items():
            if src_name not in node_names:
                errors.append(AuditError(str(path), "n8n", f"Connection source '{src_name}' not in nodes."))
            if isinstance(branches, dict):
                for main_list in branches.values():
                    if isinstance(main_list, list):
                        for group in main_list:
                            if isinstance(group, list):
                                for edge in group:
                                    tgt = edge.get("node") if isinstance(edge, dict) else None
                                    if tgt and tgt not in node_names:
                                        errors.append(
                                            AuditError(str(path), "n8n", f"Connection target '{tgt}' not in nodes.")
                                        )

    return {"file": str(path), "name": data.get("name"), "node_count": len(nodes), "errors": [asdict(e) for e in errors]}


def audit_kibana_ndjson(path: Path) -> Dict[str, Any]:
    errors: List[AuditError] = []
    records = 0
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        line = raw.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
            if not isinstance(obj, dict):
                errors.append(AuditError(str(path), "kibana", f"Line {lineno} is not a JSON object."))
            records += 1
        except Exception as exc:
            errors.append(AuditError(str(path), "kibana", f"Line {lineno} invalid JSON: {exc}"))
    if records == 0:
        errors.append(AuditError(str(path), "kibana", "NDJSON file contains zero records."))
    return {"file": str(path), "record_count": records, "errors": [asdict(e) for e in errors]}


def audit_repository(root: Path = Path(".")) -> Dict[str, Any]:
    grafana_results = [
        audit_grafana_dashboard(p) for p in sorted((root / "grafana" / "dashboards").glob("*.json"))
    ] if (root / "grafana" / "dashboards").exists() else []
    n8n_results = [
        audit_n8n_workflow(p) for p in sorted((root / "n8n" / "workflows").glob("*.json"))
    ] if (root / "n8n" / "workflows").exists() else []
    kibana_results = [
        audit_kibana_ndjson(p) for p in sorted((root / "kibana" / "dashboards").glob("*.ndjson"))
    ] if (root / "kibana" / "dashboards").exists() else []

    all_errors = (
        [e for r in grafana_results for e in r["errors"]]
        + [e for r in n8n_results for e in r["errors"]]
        + [e for r in kibana_results for e in r["errors"]]
    )

    report: Dict[str, Any] = {
        "grafana_dashboards": len(grafana_results),
        "n8n_workflows": len(n8n_results),
        "kibana_ndjson_files": len(kibana_results),
        "error_count": len(all_errors),
        "passed": len(all_errors) == 0,
        "details": {
            "grafana": grafana_results,
            "n8n": n8n_results,
            "kibana": kibana_results,
        },
        "errors": all_errors,
    }
    canonical = json.dumps(report, sort_keys=True, separators=(",", ":")).encode("utf-8")
    report["audit_sha256"] = hashlib.sha256(canonical).hexdigest()
    return report


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Grafana, Kibana & n8n Observability Schema Auditor")
    parser.add_argument("--root", type=Path, default=Path("."))
    args = parser.parse_args(argv)
    report = audit_repository(args.root)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
