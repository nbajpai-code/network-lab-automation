"""Syslog storm deduplication, flap-dampening, and root-cause correlation engine."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence

ROOT_CAUSE_PRIORITY: Dict[str, int] = {
    "POWER_FAIL": 100,
    "LINK_DOWN": 90,
    "BGP_ADJCHANGE": 75,
    "OSPF_ADJCHG": 70,
    "STP_TOPOLOGY": 60,
    "HIGH_CPU": 40,
}


@dataclass(frozen=True)
class SyslogEvent:
    """Normalized network device event for storm correlation."""

    timestamp_sec: int
    device: str
    mnemonic: str
    interface: str = ""
    severity: int = 3


@dataclass(frozen=True)
class CorrelatedIncident:
    """Deduplicated incident cluster with inferred root cause and storm suppression ratio."""

    incident_id: str
    device: str
    root_cause_mnemonic: str
    start_sec: int
    end_sec: int
    raw_event_count: int
    suppressed_count: int
    flapping_interfaces: List[str]
    dampen_recommended: bool

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def correlate_syslog_storm(
    events: Sequence[SyslogEvent],
    window_sec: int = 60,
    flap_threshold: int = 3,
) -> List[CorrelatedIncident]:
    """Group bursty syslog events per device into correlated root-cause incidents."""
    if window_sec <= 0:
        raise ValueError("window_sec must be positive.")
    if flap_threshold < 2:
        raise ValueError("flap_threshold must be >= 2.")
    if not events:
        return []

    by_device: Dict[str, List[SyslogEvent]] = {}
    for ev in events:
        by_device.setdefault(ev.device, []).append(ev)

    incidents: List[CorrelatedIncident] = []
    for device, dev_events in sorted(by_device.items()):
        ordered = sorted(dev_events, key=lambda e: e.timestamp_sec)
        clusters: List[List[SyslogEvent]] = []
        current: List[SyslogEvent] = [ordered[0]]
        for ev in ordered[1:]:
            if ev.timestamp_sec - current[-1].timestamp_sec <= window_sec:
                current.append(ev)
            else:
                clusters.append(current)
                current = [ev]
        clusters.append(current)

        for cluster in clusters:
            root = max(
                cluster,
                key=lambda e: (ROOT_CAUSE_PRIORITY.get(e.mnemonic, 10), -e.severity, -e.timestamp_sec),
            )
            iface_counts: Dict[str, int] = {}
            for ev in cluster:
                if ev.interface:
                    iface_counts[ev.interface] = iface_counts.get(ev.interface, 0) + 1
            flapping = sorted(k for k, v in iface_counts.items() if v >= flap_threshold)
            raw_n = len(cluster)
            sig = json.dumps(
                {
                    "device": device,
                    "start": cluster[0].timestamp_sec,
                    "root": root.mnemonic,
                    "count": raw_n,
                },
                sort_keys=True,
            )
            inc_id = hashlib.sha256(sig.encode("utf-8")).hexdigest()[:12]
            incidents.append(
                CorrelatedIncident(
                    incident_id=inc_id,
                    device=device,
                    root_cause_mnemonic=root.mnemonic,
                    start_sec=cluster[0].timestamp_sec,
                    end_sec=cluster[-1].timestamp_sec,
                    raw_event_count=raw_n,
                    suppressed_count=max(0, raw_n - 1),
                    flapping_interfaces=flapping,
                    dampen_recommended=bool(flapping),
                )
            )

    return incidents
