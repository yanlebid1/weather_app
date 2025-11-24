import logging
import os
import json

os.makedirs("logs", exist_ok=True)

logger = logging.getLogger("weather_app.events")
handler = logging.FileHandler("logs/events.log", encoding="utf-8", mode="a")

formatter = logging.Formatter(
    '%(asctime)s %(levelname)s %(message)s',
    datefmt='%Y-%m-%dT%H:%M:%SZ',
)
handler.setFormatter(formatter)

logger.setLevel(logging.INFO)
logger.addHandler(handler)
logger.propagate = False


def log_event(city: str, timestamp: str, file_path: str) -> None:
    """Log a structured event to JSONL file (DynamoDB-equivalent local storage)"""
    os.makedirs("logs", exist_ok=True)
    
    event = {
        "city": city,
        "timestamp": timestamp,
        "file_path": file_path,
        "event_type": "weather_saved",
    }
    
    # Append as JSONL (one JSON object per line)
    with open("logs/events.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(event) + "\n")