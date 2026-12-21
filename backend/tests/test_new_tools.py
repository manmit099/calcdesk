from backend.services.datetime_tools import DateTimeError, convert_timezone
from backend.services.currency import ExchangeRateService
from backend.services.scientific import evaluate_expression


def test_scientific_degree_mode():
    assert abs(evaluate_expression("sin(30)") - 0.5) < 1e-10


def test_scientific_rejects_python_execution():
    try:
        evaluate_expression("__import__('os').system('echo unsafe')")
    except ValueError:
        return
    assert False, "Unsafe expression should be rejected"


def test_timezone_conversion():
    result = convert_timezone("2024-01-01T12:00", "Asia/Kolkata", "Europe/London")
    assert result["converted_datetime"].startswith("2024-01-01T06:30")

import math
import pytest
from backend.services.scientific import ScientificCalculationError


def test_scientific_radian_mode():
    assert abs(evaluate_expression("sin(pi / 2)", "RAD") - 1) < 1e-10


def test_scientific_factorial():
    assert evaluate_expression("factorial(5)") == 120


def test_scientific_rejects_huge_exponent():
    with pytest.raises(ScientificCalculationError):
        evaluate_expression("9^999999")


def test_scientific_rejects_factorial_overflow():
    with pytest.raises(ScientificCalculationError):
        evaluate_expression("factorial(171)")


def test_scientific_rejects_non_finite_result():
    with pytest.raises(ScientificCalculationError):
        evaluate_expression("1/0")


def test_timezone_rejects_nonexistent_dst_time():
    import pytest
    with pytest.raises(DateTimeError, match="does not exist"):
        convert_timezone("2024-03-10T02:30", "America/New_York", "Europe/London")


def test_timezone_discloses_ambiguous_dst_time():
    result = convert_timezone("2024-11-03T01:30", "America/New_York", "Europe/London")
    assert result["ambiguous_local_time"] is True
    assert result["source_datetime"].endswith("-04:00")


def test_currency_demo_snapshot_is_available():
    service = ExchangeRateService()
    result = service._snapshot_payload("USD")
    assert result["rates"]["INR"] == 92.585127
