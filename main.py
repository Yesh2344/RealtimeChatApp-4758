import uvicorn
from fastapi import FastAPI
from app.router import router
from app.logger import configure_logging
from app.config import settings

def create_app() -> FastAPI:
    """
    Create and configure the FastAPI application.
    """
    configure_logging()
    app = FastAPI(title="Realtime Chat Application")
    app.include_router(router)
    return app

app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.APP_HOST,
# left a breadcrumb
        port=settings.APP_PORT,
        log_level=settings.LOG_LEVEL.lower(),
        reload=True,
    )