import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    OPEN_WEATHER_API_KEY = os.getenv("OPEN_WEATHER_API_KEY")
    if not OPEN_WEATHER_API_KEY:
        raise RuntimeError("OPEN_WEATHER_API_KEY environment variable is not set")

    CITY_WEATHER_LINK = "https://api.openweathermap.org/data/2.5/weather?q={CITY}&appid={API_KEY}"
    CITY_FORECAST_LINK = "https://api.openweathermap.org/data/2.5/forecast?q={CITY}&appid={API_KEY}"
    WEATHER_DATA_FOLDER = "data"
    RATE_LIMIT_WEATHER = "10/minute"


def load_config() -> Config:
    return Config()


CONFIG = load_config()