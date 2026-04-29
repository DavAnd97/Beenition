from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.common.config import config
from src.service.client.routers import crime, health, poi, school, search

SERVICE_NAME = "Beenition Client Service"

app = FastAPI(
    title=SERVICE_NAME,
    description="Endpoints to retrieve information about real-estate and provide . "
    "All requests result into direct-from-source data pull. "
    "Sync and async communication patterns are supported.",
    servers=[
        {"url": "http://localhost:8000"},
    ],
)

# CORS settings
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_CONFIG.parsed_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
    expose_headers=["*"],
)


app.include_router(health.router, prefix="/health")
app.include_router(search.router, prefix="/search")
app.include_router(crime.router, prefix="/crime")
app.include_router(school.router, prefix="/school")
app.include_router(poi.router, prefix="/poi")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="localhost", port=8000, log_level="debug")
