from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.nucleus_publish.application.use_cases_diagnostics import GetNucleusConnectorStatusUseCase
from app.modules.nucleus_publish.application.use_cases import PublishToNucleusUseCase
from app.modules.nucleus_publish.presentation.http.dependencies import get_nucleus_connector_status_use_case
from app.modules.nucleus_publish.presentation.http.dependencies import get_publish_to_nucleus_use_case
from app.modules.nucleus_publish.presentation.http.schemas import NucleusConnectorStatusDto
from app.modules.nucleus_publish.presentation.http.schemas import PublishRequest
from app.modules.nucleus_publish.presentation.http.schemas import PublishResultDto
from app.shared.api.schemas import ApiResponse

router = APIRouter(prefix="/api/v1/nucleus", tags=["nucleus-publish"])


@router.post("/publish", response_model=ApiResponse)
async def publish_to_nucleus(
    request: PublishRequest,
    use_case: Annotated[PublishToNucleusUseCase, Depends(get_publish_to_nucleus_use_case)],
) -> ApiResponse:
    result = await use_case.execute(
        local_scene_path=request.local_scene_path,
        nucleus_target_path=request.nucleus_target_path,
    )
    dto = PublishResultDto.model_validate(result.model_dump())
    return ApiResponse(success=True, data=dto.model_dump(by_alias=True), message="OK")


@router.get("/connector/status", response_model=ApiResponse)
async def get_nucleus_connector_status(
    use_case: Annotated[GetNucleusConnectorStatusUseCase, Depends(get_nucleus_connector_status_use_case)],
) -> ApiResponse:
    result = await use_case.execute()
    dto = NucleusConnectorStatusDto.model_validate(result.model_dump())
    return ApiResponse(success=True, data=dto.model_dump(by_alias=True), message="OK")
