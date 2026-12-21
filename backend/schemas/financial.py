from typing import Literal

from pydantic import BaseModel, Field, model_validator


class FinancialRequest(BaseModel):
    """Request format retained for compatibility with the current frontend."""

    calculator: Literal["emi", "sip", "lump", "gst"]
    values: list[float] = Field(min_length=3, max_length=4)

    @model_validator(mode="after")
    def validate_value_count(self):
        expected = {"emi": 3, "sip": 3, "lump": 4, "gst": 3}[self.calculator]
        if len(self.values) != expected:
            raise ValueError(f"{self.calculator.upper()} requires exactly {expected} values.")
        return self
