from fastapi import FastAPI

from app.core.config import get_settings
from app.routers import auth, tasks

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    debug=settings.debug,
)

app.include_router(auth.router)
app.include_router(tasks.router)


@app.get("/health", tags=["Health"])
def health_check() -> dict[str, str]:
    """Return service health status."""
    return {"status": "ok"}
