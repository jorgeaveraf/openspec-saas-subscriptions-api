"""Application entrypoint."""

from typing import Optional

from fastapi import FastAPI

from subscriptions_api.api.routes import router
from subscriptions_api.config import Settings
from subscriptions_api.config import load_settings
from subscriptions_api.database import create_db_engine
from subscriptions_api.database import create_session_factory
from subscriptions_api.database import init_database
from subscriptions_api.errors import register_exception_handlers


def create_app(settings: Optional[Settings] = None) -> FastAPI:
    """Create the FastAPI application and wire runtime state."""

    runtime_settings = settings or load_settings()
    engine = create_db_engine(runtime_settings.database_url)
    session_factory = create_session_factory(engine)
    init_database(engine)

    app = FastAPI(title=runtime_settings.app_name)
    app.state.settings = runtime_settings
    app.state.engine = engine
    app.state.session_factory = session_factory

    register_exception_handlers(app)
    app.include_router(router)
    return app


app = create_app()

