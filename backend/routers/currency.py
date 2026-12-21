import math
import re

from fastapi import APIRouter, HTTPException, Query

from backend.services.currency import CurrencyServiceError, exchange_rates

router = APIRouter(prefix="/api/currency", tags=["Currency"])
_CURRENCY_CODE = re.compile(r"^[A-Z]{3}$")


@router.get("/convert")
async def convert_currency(
    amount: float = Query(ge=0, le=1e15),
    from_currency: str = Query(min_length=3, max_length=3),
    to_currency: str = Query(min_length=3, max_length=3),
):
    if not math.isfinite(amount):
        raise HTTPException(status_code=422, detail="Amount must be a finite number.")
    base, target = from_currency.strip().upper(), to_currency.strip().upper()
    if not _CURRENCY_CODE.fullmatch(base) or not _CURRENCY_CODE.fullmatch(target):
        raise HTTPException(status_code=422, detail="Use three-letter currency codes, such as INR or USD.")
    try:
        data = await exchange_rates.get_rates(base)
    except CurrencyServiceError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    rates = data["rates"]
    if target not in rates:
        raise HTTPException(status_code=422, detail="The requested currency is not supported by the provider.")
    rate = float(rates[target])
    if not math.isfinite(rate) or rate <= 0:
        raise HTTPException(status_code=503, detail="The provider returned an invalid exchange rate.")
    return {
        "from": base,
        "to": target,
        "amount": amount,
        "exchange_rate": rate,
        "converted_amount": round(amount * rate, 4),
        "provider": "Exchange-rate API with bundled demo snapshot",
        "last_updated": data.get("time_last_update_utc"),
    }
