# Weather API

Weather API service built with FastAPI that fetches weather data from OpenWeatherMap. Features include caching, rate limiting, structured logging, and comprehensive test coverage.

## Features

- **Async API**: Built with FastAPI and async/await for high performance
- **Current Weather**: Get real-time weather data for any city
- **5-Day Forecast**: Get detailed 5-day weather forecasts
- **Caching**: 5-minute cache for current weather, 10-minute cache for forecasts
- **Rate Limiting**: Configurable rate limits (default: 10 requests/minute)
- **Structured Logging**: JSONL event logs (DynamoDB-equivalent) + human-readable logs
- **Local Storage**: Saves all weather responses as JSON files
- **Docker Support**: Easy deployment with Docker and docker-compose
- **CI/CD**: Automated testing with GitHub Actions
- **Comprehensive Tests**: Unit and integration tests with pytest
- **API Documentation**: Auto-generated OpenAPI/Swagger docs at `/docs`

## Tech Stack

- **Framework**: FastAPI
- **Python**: 3.12+
- **HTTP Client**: httpx (async)
- **Caching**: aiocache
- **Rate Limiting**: slowapi
- **Validation**: Pydantic
- **Testing**: pytest
- **Server**: Uvicorn

## Prerequisites

- Python 3.12 or higher
- OpenWeatherMap API key
- Docker (optional, for containerized deployment)

## Quick Start

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd weather_app
```

### 2. Create Virtual Environment

```bash
python -m venv .venv

# On Windows
.venv\Scripts\activate

# On Linux/Mac
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the root directory:

```bash
OPEN_WEATHER_API_KEY=your_api_key_here
```

You can copy `.env.example` as a template:

```bash
cp .env.example .env
# Then edit .env and add your API key
```

### 5. Run the Application

```bash
python app.py
```

The API will be available at `http://localhost:8000`

- **API Docs**: http://localhost:8000/docs
- **Alternative Docs**: http://localhost:8000/redoc

## API Endpoints

### Get Current Weather

```http
GET /weather?city=London
```

**Response:**
```json
{
  "city": "london",
  "data": {
    "weather": [{"main": "Clear", "description": "clear sky"}],
    "main": {"temp": 280.32, "pressure": 1023, "humidity": 40},
    "coord": {"lat": 51.5085, "lon": -0.1257}
  }
}
```

### Get 5-Day Forecast

```http
GET /forecast?city=London
```

**Response:**
```json
{
  "city": "london",
  "data": {
    "cod": "200",
    "cnt": 40,
    "list": [
      {
        "dt": 1599735600,
        "main": {
          "temp": 292.05,
          "temp_min": 286.3,
          "temp_max": 292.77
        },
        "weather": [{"main": "Clear", "description": "clear sky"}],
        "dt_txt": "2020-09-09 12:00:00"
      }
    ],
    "city": {"name": "London", "country": "GB"}
  }
}
```

### Health Check

```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "service": "weather_api",
  "version": "1.0.0"
}
```

## Running Tests

Run all tests:

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

Run with coverage:

```bash
pytest --cov=. --cov-report=term-missing
```

## Docker Deployment

### Using Docker Compose (Recommended)

```bash
docker-compose up --build
```

This will:
- Build the Docker image
- Start the service on port 8000
- Mount the `./data` directory for persistent storage

### Using Docker Directly

```bash
# Build the image
docker build -t weather-app .

# Run the container
docker run -p 8000:8000 \
  -e OPEN_WEATHER_API_KEY=your_api_key_here \
  -v $(pwd)/data:/app/data \
  weather-app
```

## Project Structure

```
weather_app/
├── api/
│   └── routes.py          # API route definitions
├── services/
│   └── weather_service.py # Weather data fetching logic
├── storage/
│   └── files.py           # File storage operations
├── schemas/
│   └── weather.py         # Pydantic response models
├── tests/
│   └── test_weather_api.py # Test suite
├── app.py                 # FastAPI application setup
├── config.py              # Configuration management
├── logger.py              # Logging setup
├── rate_limit.py          # Rate limiting configuration
├── requirements.txt       # Python dependencies
├── Dockerfile             # Docker image definition
├── docker-compose.yml     # Docker Compose configuration
└── README.md             # This file
```

## Configuration

### Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `OPEN_WEATHER_API_KEY` | Your OpenWeatherMap API key | Yes |

### Configurable Settings (in `config.py`)

- `RATE_LIMIT_WEATHER`: Rate limit string (default: `"10/minute"`)
- `WEATHER_DATA_FOLDER`: Directory for saved weather files (default: `"data"`)

## Logging

The application uses two logging mechanisms:

1. **Human-readable logs**: `logs/events.log` - Standard logging format
2. **Structured JSON logs**: `logs/events.jsonl` - Machine-parseable JSONL format (DynamoDB-equivalent)

Each weather request logs:
- City name
- Timestamp (ISO format)
- File path where data was saved
- Event type

## Rate Limiting

Default rate limit: **10 requests per minute** per IP address.

Rate limit errors return HTTP 429 with details about when you can retry.

## Data Storage

All weather responses are automatically saved to the `data/` directory:

- Current weather: `{city}_{timestamp}.json`
- Forecasts: `forecast_{city}_{timestamp}.json`

Files are saved in the background, so they don't slow down API responses.

## Caching

- **Current Weather**: Cached for 5 minutes
- **Forecasts**: Cached for 10 minutes

Cache keys are based on city names (normalized to lowercase).

## CI/CD

GitHub Actions workflow automatically runs tests on:
- Push to `main` or `master` branch
- Pull requests to `main` or `master` branch

See `.github/workflows/test.yml` for details.

## Error Handling

The API handles various error scenarios:

- **404**: City not found
- **422**: Invalid input (empty city name)
- **429**: Rate limit exceeded
- **500**: Internal server error
- **502/503**: Upstream service unavailable

All errors return JSON with a `detail` field describing the issue.

## API Documentation

Interactive API documentation is available at:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Both are auto-generated from your FastAPI code and include:
- Request/response schemas
- Example requests
- Error responses
- Try-it-out functionality
