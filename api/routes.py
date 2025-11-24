from fastapi import HTTPException, Request, BackgroundTasks, APIRouter
from schemas.weather import WeatherResponse, ForecastResponse
from config import CONFIG
from rate_limit import limiter
from services.weather_service import fetch_city_weather, fetch_city_forecast
from storage.files import save_city_weather_data

weather_router = APIRouter()


@weather_router.get("/", tags=["general"], summary="Root endpoint")
async def root():
    return {"message": "Weather API is running."}


@weather_router.get("/health", tags=["general"], summary="Health check")
async def health_check():
    """Health check endpoint for monitoring and load balancers."""
    return {
        "status": "healthy",
        "service": "weather_api",
    }


@weather_router.get("/weather", response_model=WeatherResponse, tags=["weather"],
                    summary="Get current weather for a city")
@limiter.limit(CONFIG.RATE_LIMIT_WEATHER)
async def get_weather_for_city(request: Request, city: str, background_tasks: BackgroundTasks):
    city = city.strip()
    if not city:
        raise HTTPException(status_code=422, detail="City query must not be empty")
    city = city.lower()

    client = request.app.state.http_client
    city_weather_forecast = await fetch_city_weather(city, client)
    background_tasks.add_task(save_city_weather_data, city, city_weather_forecast)
    return {"city": city, "data": city_weather_forecast}


@weather_router.get("/forecast", response_model=ForecastResponse, tags=["weather"],
                    summary="Get 5-day weather forecast for a city")
@limiter.limit(CONFIG.RATE_LIMIT_WEATHER)
async def get_forecast_for_city(request: Request, city: str, background_tasks: BackgroundTasks):
    city = city.strip()
    if not city:
        raise HTTPException(status_code=422, detail="City query must not be empty")
    city = city.lower()

    client = request.app.state.http_client
    city_forecast = await fetch_city_forecast(city, client)
    # Save forecast with a different prefix to distinguish from current weather
    background_tasks.add_task(save_city_weather_data, f"forecast_{city}", city_forecast)
    return {"city": city, "data": city_forecast}
