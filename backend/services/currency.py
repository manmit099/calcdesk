import math
import time
from typing import Any

import httpx


class CurrencyServiceError(Exception):
    """Raised when no valid exchange-rate source is available."""


class ExchangeRateService:
    """Fetch rates with a short cache and a bundled fallback for the demo currencies."""

    BASE_URL = "https://open.er-api.com/v6/latest/{}"
    FALLBACK_URL = "https://api.frankfurter.app/latest"
    SNAPSHOT_DATE = "2026-12-21"
    USD_RATES = {
        "USD": 1.0, "AED": 3.6725, "AUD": 1.546979, "BDT": 125.012696,
        "CAD": 1.441632, "CHF": 0.868417, "CNY": 6.708389, "EUR": 0.936057,
        "GBP": 0.782327, "INR": 92.585127, "JPY": 161.649079,
        "KRW": 1342.236277, "MYR": 4.185931, "NOK": 9.985039,
        "NZD": 1.866959, "SAR": 3.75, "SEK": 10.534984, "SGD": 1.302168,
        "THB": 34.239261, "ZAR": 17.745549,
    }

    def __init__(self, ttl_seconds: int = 900, timeout_seconds: float = 8.0):
        self.ttl_seconds = ttl_seconds
        self.timeout_seconds = timeout_seconds
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}

    def _snapshot_payload(self, base: str) -> dict[str, Any]:
        if base not in self.USD_RATES:
            raise CurrencyServiceError(
                f"{base} is not available in the offline fallback. Try USD, INR, EUR, GBP, JPY or another listed currency."
            )
        usd_base_rate = self.USD_RATES[base]
        return {
            "result": "success",
            "base_code": base,
            "rates": {code: usd_rate / usd_base_rate for code, usd_rate in self.USD_RATES.items()},
            "time_last_update_utc": f"{self.SNAPSHOT_DATE} (bundled fallback rates; may be outdated)",
            "demo_snapshot": True,
        }

    @staticmethod
    def _valid_payload(payload: Any) -> bool:
        if not isinstance(payload, dict) or payload.get("result") != "success":
            return False
        rates = payload.get("rates")
        if not isinstance(rates, dict) or not rates:
            return False
        return all(
            isinstance(rate, (int, float)) and math.isfinite(rate) and rate > 0
            for rate in rates.values()
        )

    async def get_rates(self, base: str) -> dict[str, Any]:
        now = time.monotonic()
        cached = self._cache.get(base)
        if cached and now - cached[0] < self.ttl_seconds:
            return cached[1]

        payload = None
        try:
            async with httpx.AsyncClient(timeout=self.timeout_seconds, follow_redirects=True) as client:
                response = await client.get(self.BASE_URL.format(base))
                response.raise_for_status()
                candidate = response.json()
                if self._valid_payload(candidate):
                    payload = candidate
        except (httpx.HTTPError, ValueError):
            pass

        # Frankfurter is a secondary source. It does not cover every currency,
        # so only accept it when it returns a usable rates object.
        if payload is None:
            try:
                async with httpx.AsyncClient(timeout=self.timeout_seconds, follow_redirects=True) as client:
                    response = await client.get(self.FALLBACK_URL, params={"from": base})
                    response.raise_for_status()
                    candidate = response.json()
                rates = candidate.get("rates", {}) if isinstance(candidate, dict) else {}
                if isinstance(rates, dict) and rates:
                    payload = {
                        "result": "success",
                        "base_code": base,
                        "rates": {base: 1.0, **rates},
                        "time_last_update_utc": candidate.get("date"),
                    }
            except (httpx.HTTPError, ValueError):
                pass

        if payload is None or not self._valid_payload(payload):
            payload = self._snapshot_payload(base)

        # Some providers omit the base currency from their own rate list.
        payload["rates"].setdefault(base, 1.0)
        self._cache[base] = (now, payload)
        return payload


exchange_rates = ExchangeRateService()
