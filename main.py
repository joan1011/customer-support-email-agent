"""Application entry point."""

import uvicorn
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from src.api.routes import router as api_router
from src.api.ui_routes import router as ui_router
from src.core.config import settings
from src.core.logging import setup_logging

setup_logging()

app = FastAPI(
    title="Customer Support Email Agent",
    version="0.1.0",
    description="LangGraph-powered customer support agent",
    docs_url="/api/docs",
    redoc_url="/api/redoc",
)

# API routes
app.include_router(api_router, prefix="/api/v1")

# Static assets (CSS, JS, images if any)
app.mount("/static", StaticFiles(directory="static"), name="static")

# UI page routes (must come after /static mount)
app.include_router(ui_router)


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
        port=settings.APP_PORT,
        reload=settings.APP_ENV == "development",
    )
