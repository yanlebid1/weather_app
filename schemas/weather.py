from pydantic import BaseModel
from typing import Any


class WeatherResponse(BaseModel):
    city: str
    data: dict[Any, Any]


class ForecastResponse(BaseModel):
    city: str
    data: dict[Any, Any]
