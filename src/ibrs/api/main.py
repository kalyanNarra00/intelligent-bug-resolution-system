from fastapi import FastAPI

from ibrs.api.routes import bugs, health, scan


def create_app() -> FastAPI:
    app = FastAPI(
        title="IBRS",
        description="Intelligent Bug Resolution System",
        version="0.1.0",
    )
    app.include_router(health.router, prefix="/api/v1")
    app.include_router(scan.router, prefix="/api/v1")
    app.include_router(bugs.router, prefix="/api/v1")
    return app
