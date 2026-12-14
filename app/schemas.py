"""Форматы запросов и ответов API (из них строится документация OpenAPI)."""
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class ConversionRequest(BaseModel):
    from_currency: str = Field(pattern="^[A-Za-z]{3}$", examples=["USD"])
    to_currency: str = Field(pattern="^[A-Za-z]{3}$", examples=["RUB"])
    amount: Decimal = Field(gt=0, max_digits=14, decimal_places=2, examples=[100])


class ConversionResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    from_currency: str
    to_currency: str
    amount: float
    rate: float
    result: float
    created_at: datetime


class RatesResponse(BaseModel):
    base: str
    rates: dict[str, float]
    source: str
