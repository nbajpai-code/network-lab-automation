"""Multi-window multi-burn-rate network availability SLO alerting & error-budget calculator."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict


@dataclass(frozen=True)
class SloBurnReport:
    """SRE multi-window burn-rate assessment for a network service or link."""

    service: str
    slo_target_percent: float
    error_budget_fraction: float
    short_window_burn_rate: float
    long_window_burn_rate: float
    alert_severity: str
    hours_to_exhaustion: float
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def evaluate_slo_burn_rate(
    service: str,
    slo_target_percent: float,
    short_window_error_rate: float,
    long_window_error_rate: float,
    window_days: float = 30.0,
) -> SloBurnReport:
    """Evaluate Google SRE multi-window burn rates (14.4x page, 6x high, 3x ticket)."""
    if not (90.0 <= slo_target_percent < 100.0):
        raise ValueError("slo_target_percent must be in [90.0, 100.0).")
    if not (0.0 <= short_window_error_rate <= 1.0) or not (0.0 <= long_window_error_rate <= 1.0):
        raise ValueError("Error rates must be fractions in [0.0, 1.0].")
    if window_days <= 0:
        raise ValueError("window_days must be positive.")

    error_budget = 1.0 - (slo_target_percent / 100.0)
    short_burn = short_window_error_rate / error_budget
    long_burn = long_window_error_rate / error_budget

    if short_burn >= 14.4 and long_burn >= 14.4:
        severity = "PAGE_CRITICAL"
    elif short_burn >= 6.0 and long_burn >= 6.0:
        severity = "PAGE_HIGH"
    elif short_burn >= 3.0 and long_burn >= 1.0:
        severity = "TICKET_WARN"
    else:
        severity = "OK"

    effective_burn = max(long_burn, 1e-9)
    hours_to_exhaustion = round((window_days * 24.0) / effective_burn, 2) if long_burn > 0 else float("inf")

    sig = json.dumps(
        {
            "service": service,
            "slo": slo_target_percent,
            "short": round(short_burn, 3),
            "long": round(long_burn, 3),
            "severity": severity,
        },
        sort_keys=True,
    )
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return SloBurnReport(
        service=service,
        slo_target_percent=slo_target_percent,
        error_budget_fraction=round(error_budget, 6),
        short_window_burn_rate=round(short_burn, 3),
        long_window_burn_rate=round(long_burn, 3),
        alert_severity=severity,
        hours_to_exhaustion=hours_to_exhaustion,
        digest_sha256=digest,
    )
