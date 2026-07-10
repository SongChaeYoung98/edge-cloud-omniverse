from fastapi import FastAPI
from fastapi import Request
from fastapi.responses import JSONResponse

from app.shared.api.schemas import ApiResponse
from app.shared.domain.errors import BusinessError


def register_exception_handlers(app: FastAPI) -> None:
    @app.exception_handler(BusinessError)
    async def handle_business_error(_: Request, exc: BusinessError) -> JSONResponse:
        return JSONResponse(
            status_code=400,
            content=ApiResponse(success=False, data=None, message=exc.message).model_dump(),
        )

    @app.exception_handler(Exception)
    async def handle_unexpected_error(_: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content=ApiResponse(success=False, data=None, message="Internal server error").model_dump(),
        )
