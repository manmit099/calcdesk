from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator
from backend.services.scientific import ScientificCalculationError, evaluate_expression

router = APIRouter(prefix="/api/scientific", tags=["Scientific calculator"])


class ScientificRequest(BaseModel):
    expression: str = Field(min_length=1, max_length=250)
    angle_mode: str = "DEG"

    @field_validator("expression")
    @classmethod
    def expression_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Expression cannot be blank.")
        return value

    @field_validator("angle_mode")
    @classmethod
    def valid_angle_mode(cls, value: str) -> str:
        value = value.upper()
        if value not in {"DEG", "RAD"}:
            raise ValueError("Angle mode must be DEG or RAD.")
        return value


@router.post("/calculate")
def calculate(request: ScientificRequest):
    try:
        result = evaluate_expression(request.expression, request.angle_mode)
    except ScientificCalculationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    return {"expression": request.expression, "result": result, "angle_mode": request.angle_mode}
