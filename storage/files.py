from datetime import datetime, timezone
import os
import json
from config import CONFIG
from logger import logger, log_event


def save_city_weather_data(city: str, weather_response: dict):
    """Save weather data to a JSON file and log the event"""
    timestamp = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    format_timestamp = timestamp.replace(" ", "_").replace(":", "-")
    
    base_dir = os.path.join(os.getcwd(), CONFIG.WEATHER_DATA_FOLDER)
    os.makedirs(base_dir, exist_ok=True)
    filepath = os.path.join(base_dir, f"{city}_{format_timestamp}.json")
    
    # Save weather data to a file
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(json.dumps(weather_response, indent=2))
    
    # Human-readable log (for debugging/monitoring)
    logger.info("weather_saved city=%s timestamp=%s file_path=%s", city, timestamp, filepath)
    
    # Structured event log (JSONL format - easy to migrate to DynamoDB)
    # Use ISO format timestamp for structured logs
    iso_timestamp = datetime.now(timezone.utc).isoformat()
    log_event(city, iso_timestamp, filepath)
