"""Получение курсов валют из стороннего API."""
import os
from decimal import Decimal

import httpx
from fastapi import HTTPException

API_URL = os.getenv("RATES_API_URL", "https://open.er-api.com/v6/latest")
SOURCE = "https://www.exchangerate-api.com"


def get_rates(base: str) -> dict[str, Decimal]:
    """Возвращает курсы всех валют относительно base."""
    try:
        response = httpx.get(f"{API_URL}/{base.upper()}", timeout=10)
        response.raise_for_status()
        data = response.json()
    except (httpx.HTTPError, ValueError):
        raise HTTPException(502, "Сервис курсов валют недоступен")

    if data.get("result") != "success":
        if data.get("error-type") == "unsupported-code":
            raise HTTPException(404, f"Неизвестная валюта: {base.upper()}")
        raise HTTPException(502, "Сервис курсов валют вернул ошибку")

    return {code: Decimal(str(rate)) for code, rate in data["rates"].items()}
