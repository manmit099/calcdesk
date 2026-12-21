from fastapi import APIRouter, HTTPException

from backend.schemas.financial import FinancialRequest
from backend.services.financial import CalculationError, calculate_financial

router = APIRouter(prefix="/api/financial", tags=["Financial calculators"])


@router.post("/calculate")
def calculate(request: FinancialRequest):
    try:
        results = calculate_financial(request.calculator, request.values)
    except CalculationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"calculator": request.calculator, "results": results}
