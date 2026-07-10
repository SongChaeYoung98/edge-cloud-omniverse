from fastapi import FastAPI

from app.modules.health.presentation.http import build_health_router
from app.modules.nucleus_publish.presentation.http.router import router as nucleus_publish_router
from app.modules.omniverse.presentation.http.router import router as omniverse_router
from app.modules.scene_sync.presentation.http.router import router as scene_sync_router
from app.modules.telemetry_projection.presentation.http.router import router as telemetry_projection_router
from app.shared.api.exception_handlers import register_exception_handlers
from app.shared.config.settings import get_settings
from app.shared.logging.middleware import request_context_middleware
from app.shared.logging.setup import configure_logging
from app.shared.observability.middleware import access_log_middleware


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging()
    app = FastAPI(
        title="Edge Cloud Omniverse Adapter API",
        version="0.1.0",
        description="Python bridge API between Omniverse clients and edge_cloud.",
    )

    register_exception_handlers(app)
    app.middleware("http")(request_context_middleware)
    app.middleware("http")(access_log_middleware)
    app.include_router(build_health_router(settings))
    app.include_router(omniverse_router)
    app.include_router(scene_sync_router)
    app.include_router(telemetry_projection_router)
    app.include_router(nucleus_publish_router)
    return app
