"""Financial calculation services with explicit input and range checks."""
import math


class CalculationError(ValueError):
    """Raised when formula inputs are invalid or results exceed safe limits."""


def _finite_non_negative(values: tuple[float, ...]) -> None:
    if any(not math.isfinite(value) or value < 0 for value in values):
        raise CalculationError("All values must be finite, non-negative numbers.")
    if any(value > 1e12 for value in values):
        raise CalculationError("An input exceeds the supported maximum (1,000,000,000,000).")


def _money(value: float) -> float:
    if not math.isfinite(value) or abs(value) > 1e15:
        raise CalculationError("The result is outside the supported numeric range.")
    return round(value, 2)


def _months(years: float, label: str) -> int:
    if years <= 0 or years > 100:
        raise CalculationError(f"{label} must be greater than zero and no more than 100 years.")
    return max(1, round(years * 12))


def calculate_emi(principal: float, annual_rate: float, years: float) -> list[dict]:
    _finite_non_negative((principal, annual_rate, years))
    if annual_rate > 100:
        raise CalculationError("Annual interest rate cannot exceed 100%.")
    months = _months(years, "Loan tenure")
    monthly_rate = annual_rate / 1200
    if monthly_rate == 0:
        emi = principal / months
    else:
        factor = (1 + monthly_rate) ** months
        emi = principal * monthly_rate * factor / (factor - 1)
    total_payment = emi * months
    return _format_results([("Monthly EMI", emi), ("Total interest", total_payment - principal), ("Total payment", total_payment)])


def calculate_sip(monthly: float, annual_rate: float, years: float) -> list[dict]:
    _finite_non_negative((monthly, annual_rate, years))
    if annual_rate > 100:
        raise CalculationError("Expected annual return cannot exceed 100%.")
    months = _months(years, "Investment period")
    monthly_rate = annual_rate / 1200
    invested = monthly * months
    # Contributions are assumed at the beginning of each month (annuity due).
    future_value = invested if monthly_rate == 0 else monthly * (((1 + monthly_rate) ** months - 1) / monthly_rate) * (1 + monthly_rate)
    return _format_results([("Amount invested", invested), ("Estimated returns", future_value - invested), ("Future value", future_value)])


def calculate_compound_interest(principal: float, annual_rate: float, years: float, frequency: float) -> list[dict]:
    _finite_non_negative((principal, annual_rate, years, frequency))
    if annual_rate > 100 or years <= 0 or years > 100:
        raise CalculationError("Rate must be at most 100% and period must be between 0 and 100 years.")
    if frequency < 1 or not frequency.is_integer() or frequency > 365:
        raise CalculationError("Compounding frequency must be a whole number from 1 to 365.")
    final_amount = principal * (1 + annual_rate / 100 / frequency) ** (frequency * years)
    return _format_results([("Interest earned", final_amount - principal), ("Final amount", final_amount)])


def calculate_gst(amount: float, tax_rate: float, mode: float) -> list[dict]:
    _finite_non_negative((amount, tax_rate, mode))
    if tax_rate > 100 or mode not in (1, 2):
        raise CalculationError("GST rate must be between 0 and 100%; mode must be 1 (add) or 2 (remove).")
    before_tax = amount if mode == 1 else amount / (1 + tax_rate / 100)
    tax = before_tax * tax_rate / 100
    return _format_results([("Price before tax", before_tax), ("Tax", tax), ("Total", before_tax + tax)])


def calculate_financial(calculator: str, values: list[float]) -> list[dict]:
    functions = {"emi": calculate_emi, "sip": calculate_sip, "lump": calculate_compound_interest, "gst": calculate_gst}
    try:
        function = functions[calculator]
    except KeyError as exc:
        raise CalculationError("Unknown financial calculator.") from exc
    try:
        return function(*values)
    except TypeError as exc:
        raise CalculationError("Incorrect number of values for this calculator.") from exc


def _format_results(items: list[tuple[str, float]]) -> list[dict]:
    return [{"label": label, "value": _money(value)} for label, value in items]
