"""Unit tests for scripts.slo_burnrate."""

import math
import pytest

from scripts.slo_burnrate import evaluate_slo_burn_rate


def test_slo_page_critical_on_fast_burn() -> None:
    # 99.9% SLO -> error budget 0.001; 2% error rate -> 20x burn
    rep = evaluate_slo_burn_rate("core-backbone", 99.9, 0.02, 0.015)
    assert rep.alert_severity == "PAGE_CRITICAL"
    assert rep.short_window_burn_rate == 20.0
    assert rep.hours_to_exhaustion == 48.0
    assert len(rep.digest_sha256) == 64


def test_slo_ok_when_zero_errors() -> None:
    rep = evaluate_slo_burn_rate("branch-wan", 99.95, 0.0, 0.0)
    assert rep.alert_severity == "OK"
    assert math.isinf(rep.hours_to_exhaustion)


def test_slo_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        evaluate_slo_burn_rate("x", 100.0, 0.01, 0.01)
    with pytest.raises(ValueError):
        evaluate_slo_burn_rate("x", 99.9, -0.1, 0.0)
