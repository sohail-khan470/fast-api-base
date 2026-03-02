from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from starlette import status
from app.core.config import Settings, get_settings
from app.core.logging import logger
from app.api.v1.router import router as v1_routes

settings = get_settings()

app = FastAPI(
    title="Recruitment API",
    description="API for managing recruitment, job postings, categories, and locations",
    version="1.0.0",
    openapi_tags=[
        {"name": "Users", "description": "User management endpoints"},
        {"name": "Roles", "description": "Role management endpoints"},
        {"name": "Auth", "description": "Authentication endpoints"},
        {"name": "Admin", "description": "Admin management endpoints"},
        {"name": "Job Postings", "description": "Job posting management endpoints"},
        {"name": "Categories", "description": "Category management endpoints"},
        {"name": "Locations", "description": "Location management endpoints"},
    ],
)

origins = [
    "http://localhost:3001",
    "http://localhost:3000",  # your current frontend
]

# Configure CORS
# allowed_origins = (
#     settings.CORS_ORIGINS.split(",") if settings.CORS_ORIGINS != "*" else ["*"]
# )
app.add_middleware(
    CORSMiddleware,
    allow_origins="*",
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(v1_routes, prefix="/api/v1")


@app.get("/health", status_code=status.HTTP_200_OK)
async def get_health():

    # return {"info": "server is healthy up and running"}
    try:
        logger.info("Is healthy and running")
        return {"info": "server is healthy up and running"}
    except Exception as e:
        logger.error("Error server is Un-Healty")
