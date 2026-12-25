from __future__ import annotations

import json
from pathlib import Path

from scripts.dashboard_audit import audit_grafana_dashboard, audit_n8n_workflow, audit_repository

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_repo_observability_dashboards_and_n8n_workflows_pass_audit():
    report = audit_repository(REPO_ROOT)
    assert report["grafana_dashboards"] >= 4
    assert report["n8n_workflows"] >= 2
    assert report["kibana_ndjson_files"] >= 1
    assert report["error_count"] == 0
    assert report["passed"] is True
    assert len(report["audit_sha256"]) == 64


def test_auditor_catches_duplicate_panel_ids_and_broken_n8n_connections(tmp_path: Path):
    bad_dash = tmp_path / "bad_dash.json"
    bad_dash.write_text(
        json.dumps({"title": "Broken", "panels": [{"id": 1}, {"id": 1}]}),
        encoding="utf-8",
    )
    dash_res = audit_grafana_dashboard(bad_dash)
    assert any("Duplicate panel id=1" in e["message"] for e in dash_res["errors"])

    bad_wf = tmp_path / "bad_wf.json"
    bad_wf.write_text(
        json.dumps(
            {
                "name": "Broken WF",
                "nodes": [{"name": "Start", "type": "n8n-nodes-base.noOp"}],
                "connections": {"Start": {"main": [[{"node": "MissingNode"}]]}},
            }
        ),
        encoding="utf-8",
    )
    wf_res = audit_n8n_workflow(bad_wf)
    assert len(wf_res["errors"]) >= 2
