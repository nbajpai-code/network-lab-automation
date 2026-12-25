from __future__ import annotations

from pathlib import Path

from scripts.syslog_validator import (
    parse_cisco_syslog,
    run_smoke_validation,
    validate_grok_patterns_file,
)

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_grok_patterns_and_sample_syslog_smoke_validation():
    assert validate_grok_patterns_file(REPO_ROOT / "logstash/patterns/cisco-patterns") == []
    report = run_smoke_validation(REPO_ROOT / "logstash/patterns/cisco-patterns")
    assert report["passed"] is True
    assert report["samples_parsed"] == 5
    assert report["routed_high"] == 2
    assert report["routed_medium"] == 2


def test_parse_cisco_syslog_extracts_interface_protocol_and_routing():
    ev = parse_cisco_syslog(
        "Dec 25 14:10:00 core-sw-01 %LINK-3-UPDOWN: Interface TenGigabitEthernet1/0/2 changed state to down (MAC aabb.ccdd.eeff)"
    )
    assert ev is not None
    assert ev.hostname == "core-sw-01"
    assert ev.severity == "HIGH"
    assert ev.route_webhook == "high-severity-alert"
    assert ev.interface == "TenGigabitEthernet1/0/2"
    assert ev.mac_address == "aabb.ccdd.eeff"
    assert ev.event_type == "interface_state_change"
