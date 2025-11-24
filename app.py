from fastapi import FastAPI
from httpx import AsyncClient, Timeout
import uvicorn

from contextlib import asynccontextmanager
from api.routes import weather_router

from rate_limit import limiter, rate_limit_exception, rate_limit_handler


@asynccontextmanager
async def lifespan(fast_api_app: FastAPI):
    fast_api_app.state.http_client = AsyncClient(timeout=Timeout(10.0))
    try:
        yield
    finally:
        await fast_api_app.state.http_client.aclose()


app = FastAPI(lifespan=lifespan, title="Weather API")
app.state.limiter = limiter
app.add_exception_handler(rate_limit_exception, rate_limit_handler)
app.include_router(weather_router, prefix="")

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)
