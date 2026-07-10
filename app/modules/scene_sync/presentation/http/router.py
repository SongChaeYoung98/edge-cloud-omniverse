from typing import Annotated

from fastapi import APIRouter, Depends

from app.modules.scene_sync.application.use_cases import GetSceneSyncJobUseCase
from app.modules.scene_sync.application.use_cases import ScheduleSceneSyncUseCase
from app.modules.scene_sync.presentation.http.dependencies import get_scene_sync_job_use_case
from app.modules.scene_sync.presentation.http.dependencies import get_schedule_scene_sync_use_case
from app.modules.scene_sync.presentation.http.schemas import SceneSyncJobDto, ScheduleSceneSyncRequest
from app.shared.api.schemas import ApiResponse

router = APIRouter(prefix="/api/v1/scene-sync", tags=["scene-sync"])


@router.post("/jobs", response_model=ApiResponse)
async def schedule_scene_sync(
    request: ScheduleSceneSyncRequest,
    use_case: Annotated[ScheduleSceneSyncUseCase, Depends(get_schedule_scene_sync_use_case)],
) -> ApiResponse:
    job = await use_case.execute(request.scene_id)
    dto = SceneSyncJobDto.model_validate(job.model_dump())
    return ApiResponse(success=True, data=dto.model_dump(by_alias=True), message="OK")


@router.get("/jobs/{sync_job_id}", response_model=ApiResponse)
async def get_scene_sync_job(
    sync_job_id: str,
    use_case: Annotated[GetSceneSyncJobUseCase, Depends(get_scene_sync_job_use_case)],
) -> ApiResponse:
    job = await use_case.execute(sync_job_id)
    dto = SceneSyncJobDto.model_validate(job.model_dump())
    return ApiResponse(success=True, data=dto.model_dump(by_alias=True), message="OK")
