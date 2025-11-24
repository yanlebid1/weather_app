from fastapi import HTTPException
from httpx import AsyncClient, RequestError
from aiocache import cached
from config import CONFIG


async def get_city_weather_forecast(city: str, client: AsyncClient):
    weather_link = CONFIG.CITY_WEATHER_LINK.format(CITY=city, API_KEY=CONFIG.OPEN_WEATHER_API_KEY)
    try:
        response = await client.get(weather_link)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="City not found")
        if response.status_code == 502 or response.status_code == 503:
            raise HTTPException(status_code=502, detail="Service unavailable")
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="Error fetching city weather forecast")
        return response.json()

    except RequestError:
        raise HTTPException(status_code=500, detail="Error fetching city weather forecast")


@cached(ttl=60 * 5)
async def fetch_city_weather(city: str, client: AsyncClient):
    return await get_city_weather_forecast(city, client)


async def get_city_forecast(city: str, client: AsyncClient):
    forecast_link = CONFIG.CITY_FORECAST_LINK.format(CITY=city, API_KEY=CONFIG.OPEN_WEATHER_API_KEY)
    try:
        response = await client.get(forecast_link)
        if response.status_code == 404:
            raise HTTPException(status_code=404, detail="City not found")
        if response.status_code in (502, 503):
            raise HTTPException(status_code=502, detail="Service unavailable")
        if response.status_code != 200:
            raise HTTPException(
                status_code=response.status_code,
                detail="Error fetching city forecast",
            )
        return response.json()
    except RequestError:
        raise HTTPException(status_code=500, detail="Error fetching city forecast")


@cached(ttl=60 * 10)  # 10-minute cache for forecast (longer than current weather)
async def fetch_city_forecast(city: str, client: AsyncClient):
    return await get_city_forecast(city, client)
