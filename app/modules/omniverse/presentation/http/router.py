from datetime import datetime
from typing import Annotated

from fastapi import APIRouter
from fastapi import Depends
from fastapi import Query

from app.modules.omniverse.presentation.http.dependencies import OmniverseUseCases
from app.modules.omniverse.presentation.http.dependencies import get_omniverse_use_cases
from app.modules.omniverse.presentation.http.mappers import to_edge_timeline_dto
from app.modules.omniverse.presentation.http.mappers import to_location_snapshot_dto
from app.modules.omniverse.presentation.http.mappers import to_scene_snapshot_dto
from app.modules.omniverse.presentation.http.mappers import to_sync_status_dto
from app.modules.omniverse.presentation.http.dependencies import verify_omniverse_api_key
from app.shared.api.schemas import ApiResponse

router = APIRouter(
    prefix="/api/v1/omniverse",
    tags=["omniverse"],
    dependencies=[Depends(verify_omniverse_api_key)],
)


@router.get("/scene", response_model=ApiResponse)
async def get_scene_snapshot(
    use_cases: Annotated[OmniverseUseCases, Depends(get_omniverse_use_cases)],
    from_: Annotated[datetime | None, Query(alias="from")] = None,
    to: datetime | None = None,
) -> ApiResponse:
    data = to_scene_snapshot_dto(await use_cases.get_scene_snapshot.execute(from_, to))
    return ApiResponse(success=True, data=data.model_dump(by_alias=True), message="OK")


@router.get("/locations/{location_id}/snapshot", response_model=ApiResponse)
async def get_location_snapshot(
    location_id: int,
    use_cases: Annotated[OmniverseUseCases, Depends(get_omniverse_use_cases)],
    from_: Annotated[datetime | None, Query(alias="from")] = None,
    to: datetime | None = None,
) -> ApiResponse:
    data = to_location_snapshot_dto(await use_cases.get_location_snapshot.execute(location_id, from_, to))
    return ApiResponse(success=True, data=data.model_dump(by_alias=True), message="OK")


@router.get("/edges/{edge_id}/timeline", response_model=ApiResponse)
async def get_edge_timeline(
    edge_id: int,
    use_cases: Annotated[OmniverseUseCases, Depends(get_omniverse_use_cases)],
    from_: Annotated[datetime | None, Query(alias="from")] = None,
    to: datetime | None = None,
) -> ApiResponse:
    data = to_edge_timeline_dto(await use_cases.get_edge_timeline.execute(edge_id, from_, to))
    return ApiResponse(success=True, data=data.model_dump(by_alias=True), message="OK")


@router.get("/sync/status", response_model=ApiResponse)
async def get_sync_status(
    use_cases: Annotated[OmniverseUseCases, Depends(get_omniverse_use_cases)],
) -> ApiResponse:
    data = to_sync_status_dto(await use_cases.get_sync_status.execute())
    return ApiResponse(success=True, data=data.model_dump(by_alias=True), message="OK")


@router.get("/upstream/capabilities", response_model=ApiResponse)
async def get_upstream_capabilities(
    use_cases: Annotated[OmniverseUseCases, Depends(get_omniverse_use_cases)],
) -> ApiResponse:
    data = await use_cases.get_upstream_capabilities.execute()
    return ApiResponse(success=True, data=data.model_dump(by_alias=True), message="OK")
