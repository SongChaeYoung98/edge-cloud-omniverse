from fastapi import APIRouter

from app.shared.api.schemas import ApiResponse
from app.shared.config.settings import Settings


def build_health_router(settings: Settings) -> APIRouter:
    router = APIRouter(tags=["health"])

    @router.get("/healthz", response_model=ApiResponse)
    async def healthz() -> ApiResponse:
        return ApiResponse(
            success=True,
            data={
                "status": "UP",
                "service": settings.app_name,
                "environment": settings.environment,
            },
            message="OK",
        )

    return router
