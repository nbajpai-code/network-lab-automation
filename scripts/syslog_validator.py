#!/usr/bin/env python3
"""
Cisco IOS/NX-OS Syslog Parser, Grok Pattern Checker & n8n Severity Router (v1.1.0).

Validates logstash/patterns/cisco-patterns, parses Cisco syslog events into
n8n-compatible JSON alert envelopes (matching n8n/workflows/*.json), and
computes severity routing (HIGH / MEDIUM / INFO).

Zero extra dependencies (Python stdlib only).
"""

from __future__ import annotations

import argparse
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Sequence

_SYSLOG_RE = re.compile(
    r"^(?:(?P<ts>[A-Z][a-z]{2}\s+\d{1,2}(?:\s+\d{4})?\s+\d{2}:\d{2}:\d{2}):?\s+)?"
    r"(?:(?P<host>[A-Za-z0-9._-]+)\s+)?"
    r"%(?P<facility>[A-Z0-9_]+)-(?P<level>[0-7])-(?P<mnemonic>[A-Z0-9_]+):\s*(?P<msg>.+)$"
)
_IFACE_RE = re.compile(
    r"\b(?:(?:Ten)?GigabitEthernet|FastEthernet|Ethernet|Serial|Port-channel|Vlan|Loopback|Tunnel)\d+(?:[./]\d+){0,2}\b",
    re.IGNORECASE,
)
_PROTO_RE = re.compile(r"\b(EIGRP|OSPF|BGP|ISIS|RIP|CDP|LLDP|STP|RSTP|MSTP|VRRP|HSRP|GLBP)\b")
_MAC_RE = re.compile(r"\b(?:[A-Fa-f0-9]{4}\.){2}[A-Fa-f0-9]{4}\b")

REQUIRED_GROK_PATTERNS = {
    "CISCO_FACILITY",
    "CISCO_SEVERITY",
    "CISCO_MNEMONIC",
    "CISCO_MESSAGE_ID",
    "CISCO_INTERFACE",
    "CISCO_PROTOCOL",
    "CISCO_SYSLOG",
}


@dataclass(frozen=True)
class ParsedSyslogEvent:
    hostname: str
    facility: str
    severity_level: int
    severity: str  # HIGH | MEDIUM | INFO
    mnemonic: str
    message_id: str
    event_type: str
    route_webhook: Optional[str]
    interface: Optional[str]
    protocol: Optional[str]
    mac_address: Optional[str]
    message: str
    timestamp: str


def validate_grok_patterns_file(path: Path) -> List[str]:
    """Ensure required Cisco Grok pattern definitions exist in logstash/patterns/cisco-patterns."""
    if not path.exists():
        return [f"Missing Grok patterns file: {path}"]
    defined = set()
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        name = line.split()[0]
        defined.add(name)
    missing = sorted(REQUIRED_GROK_PATTERNS - defined)
    return [f"Missing required Grok pattern: {m}" for m in missing]


def _classify_event_type(facility: str, mnemonic: str, message: str) -> str:
    blob = f"{facility} {mnemonic} {message}".upper()
    if "LINK" in blob or "LINEPROTO" in blob or "UPDOWN" in blob:
        return "interface_state_change"
    if "BGP" in blob or "OSPF" in blob or "EIGRP" in blob or "ADJCHANGE" in blob:
        return "routing_protocol_event"
    if "SEC_LOGIN" in blob or "LOGIN" in blob or "AUTH" in blob:
        return "authentication_event"
    if "ACL" in blob or "DENY" in blob or "DENIED" in blob:
        return "acl_security_event"
    return "general_network_event"


def parse_cisco_syslog(line: str) -> Optional[ParsedSyslogEvent]:
    """Parse a Cisco IOS/NX-OS syslog line into a structured event + n8n route."""
    m = _SYSLOG_RE.match(line.strip())
    if not m:
        return None
    level = int(m.group("level"))
    if level <= 3:
        sev = "HIGH"
        webhook: Optional[str] = "high-severity-alert"
    elif level <= 5:
        sev = "MEDIUM"
        webhook = "medium-severity-alert"
    else:
        sev = "INFO"
        webhook = None

    facility = m.group("facility")
    mnemonic = m.group("mnemonic")
    msg = m.group("msg").strip()
    iface_m = _IFACE_RE.search(msg)
    proto_m = _PROTO_RE.search(f"{facility} {msg}")
    mac_m = _MAC_RE.search(msg)

    return ParsedSyslogEvent(
        hostname=m.group("host") or "unknown-device",
        facility=facility,
        severity_level=level,
        severity=sev,
        mnemonic=mnemonic,
        message_id=f"{facility}-{level}-{mnemonic}",
        event_type=_classify_event_type(facility, mnemonic, msg),
        route_webhook=webhook,
        interface=iface_m.group(0) if iface_m else None,
        protocol=proto_m.group(1) if proto_m else None,
        mac_address=mac_m.group(0) if mac_m else None,
        message=msg,
        timestamp=m.group("ts") or datetime.now(timezone.utc).isoformat(),
    )


SAMPLE_CISCO_LOGS: List[str] = [
    "Dec 25 12:00:01 core-rtr-01 %LINK-3-UPDOWN: Interface GigabitEthernet0/0/1, changed state to down",
    "Dec 25 12:01:12 edge-fw-02 %BGP-3-NOTIFICATION: sent to neighbor 10.20.30.1 (hold time expired)",
    "Dec 25 12:02:05 dist-sw-04 %SEC_LOGIN-4-LOGIN_FAILED: Login failed [user: admin] from 198.51.100.42",
    "Dec 25 12:03:40 access-sw-09 %LINEPROTO-5-UPDOWN: Line protocol on Interface Vlan100, changed state to up",
    "Dec 25 12:04:15 core-rtr-01 %SYS-6-CONFIG_I: Configured from console by netops",
]


def run_smoke_validation(patterns_path: Path = Path("logstash/patterns/cisco-patterns")) -> Dict[str, Any]:
    pattern_errors = validate_grok_patterns_file(patterns_path)
    parsed = [parse_cisco_syslog(line) for line in SAMPLE_CISCO_LOGS]
    valid_events = [asdict(ev) for ev in parsed if ev is not None]
    unparsed_count = sum(1 for ev in parsed if ev is None)
    return {
        "pattern_errors": pattern_errors,
        "samples_total": len(SAMPLE_CISCO_LOGS),
        "samples_parsed": len(valid_events),
        "unparsed_count": unparsed_count,
        "routed_high": sum(1 for e in valid_events if e["severity"] == "HIGH"),
        "routed_medium": sum(1 for e in valid_events if e["severity"] == "MEDIUM"),
        "passed": len(pattern_errors) == 0 and unparsed_count == 0,
        "events": valid_events,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Cisco Syslog Parser & n8n Router Validator")
    parser.add_argument("--patterns", type=Path, default=Path("logstash/patterns/cisco-patterns"))
    args = parser.parse_args(argv)
    report = run_smoke_validation(args.patterns)
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
