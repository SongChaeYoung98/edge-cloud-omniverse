from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.telemetry_projection.application.use_cases import ProjectTelemetryUseCase
from app.modules.telemetry_projection.domain.models import TelemetryFrame
from app.modules.telemetry_projection.presentation.http.dependencies import get_project_telemetry_use_case
from app.modules.telemetry_projection.presentation.http.schemas import TelemetryFrameRequest
from app.modules.telemetry_projection.presentation.http.schemas import TelemetryProjectionDto
from app.shared.api.schemas import ApiResponse

router = APIRouter(prefix="/api/v1/telemetry", tags=["telemetry-projection"])


@router.post("/project", response_model=ApiResponse)
async def project_telemetry(
    request: TelemetryFrameRequest,
    use_case: Annotated[ProjectTelemetryUseCase, Depends(get_project_telemetry_use_case)],
) -> ApiResponse:
    projections = await use_case.execute(TelemetryFrame.model_validate(request.model_dump()))
    dto = [TelemetryProjectionDto.model_validate(item.model_dump()) for item in projections]
    return ApiResponse(success=True, data=[item.model_dump(by_alias=True) for item in dto], message="OK")
