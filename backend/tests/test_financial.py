import pytest

from backend.services.financial import (
    CalculationError,
    calculate_compound_interest,
    calculate_emi,
    calculate_financial,
    calculate_gst,
    calculate_sip,
)


def values(results):
    return [item["value"] for item in results]


def test_zero_interest_emi():
    assert values(calculate_emi(12000, 0, 1)) == [1000.0, 0.0, 12000.0]


def test_sip_zero_return():
    assert values(calculate_sip(1000, 0, 1)) == [12000.0, 0.0, 12000.0]


def test_compound_interest_annual():
    assert values(calculate_compound_interest(1000, 10, 1, 1)) == [100.0, 1100.0]


def test_gst_add():
    assert values(calculate_gst(1000, 18, 1)) == [1000.0, 180.0, 1180.0]


def test_gst_remove():
    assert values(calculate_gst(1180, 18, 2)) == [1000.0, 180.0, 1180.0]


def test_reject_zero_emi_tenure():
    with pytest.raises(CalculationError):
        calculate_emi(10000, 8, 0)


def test_reject_fractional_compounding_frequency():
    with pytest.raises(CalculationError):
        calculate_compound_interest(1000, 8, 2, 1.5)


def test_dispatcher_rejects_unknown_calculator():
    with pytest.raises(CalculationError):
        calculate_financial("unknown", [1, 2, 3])
