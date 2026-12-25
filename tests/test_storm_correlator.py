"""Unit tests for scripts.storm_correlator."""

import pytest

from scripts.storm_correlator import SyslogEvent, correlate_syslog_storm


def test_correlate_link_down_suppresses_downstream_bgp_and_ospf() -> None:
    events = [
        SyslogEvent(100, "core-rtr-1", "LINK_DOWN", "Eth1/1", severity=2),
        SyslogEvent(102, "core-rtr-1", "OSPF_ADJCHG", "Eth1/1", severity=3),
        SyslogEvent(104, "core-rtr-1", "BGP_ADJCHANGE", "Eth1/1", severity=3),
        SyslogEvent(106, "core-rtr-1", "LINK_DOWN", "Eth1/1", severity=2),
    ]
    incidents = correlate_syslog_storm(events, window_sec=30, flap_threshold=3)
    assert len(incidents) == 1
    inc = incidents[0]
    assert inc.root_cause_mnemonic == "LINK_DOWN"
    assert inc.raw_event_count == 4
    assert inc.suppressed_count == 3
    assert inc.flapping_interfaces == ["Eth1/1"]
    assert inc.dampen_recommended is True


def test_separate_windows_create_distinct_incidents() -> None:
    events = [
        SyslogEvent(10, "edge-sw-2", "STP_TOPOLOGY", "Gi0/1"),
        SyslogEvent(200, "edge-sw-2", "POWER_FAIL", ""),
    ]
    incidents = correlate_syslog_storm(events, window_sec=60)
    assert len(incidents) == 2
    assert incidents[0].root_cause_mnemonic == "STP_TOPOLOGY"
    assert incidents[1].root_cause_mnemonic == "POWER_FAIL"


def test_invalid_params_raise() -> None:
    with pytest.raises(ValueError):
        correlate_syslog_storm([], window_sec=0)
    with pytest.raises(ValueError):
        correlate_syslog_storm([], flap_threshold=1)
