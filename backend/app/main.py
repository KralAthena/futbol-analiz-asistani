from fastapi import FastAPI

from .api.routes import router as api_router
from .db.session import Base, engine


def create_app() -> FastAPI:
    app = FastAPI(
        title="Football Analytics API",
        version="0.1.0",
        description="Backend for multi-league football analytics and QA assistant.",
    )

    Base.metadata.create_all(bind=engine)

    app.include_router(api_router, prefix="/api")

    return app


app = create_app()

