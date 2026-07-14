from functools import lru_cache

from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request
from fastapi import status

from app.modules.omniverse.application.services import WindowPolicy
from app.modules.omniverse.application.use_cases import GetEdgeTimelineUseCase
from app.modules.omniverse.application.use_cases import GetLocationSnapshotUseCase
from app.modules.omniverse.application.use_cases import GetSceneSnapshotUseCase
from app.modules.omniverse.application.use_cases import GetSyncStatusUseCase
from app.modules.omniverse.application.use_cases import GetUpstreamCapabilitiesUseCase
from app.modules.omniverse.infrastructure.gateways.edge_cloud_gateway import EdgeCloudOmniverseGateway
from app.shared.config.settings import Settings
from app.shared.config.settings import get_settings


@lru_cache
def get_edge_cloud_omniverse_gateway() -> EdgeCloudOmniverseGateway:
    return EdgeCloudOmniverseGateway(get_settings())


class OmniverseUseCases:
    def __init__(
        self,
        get_scene_snapshot: GetSceneSnapshotUseCase,
        get_location_snapshot: GetLocationSnapshotUseCase,
        get_edge_timeline: GetEdgeTimelineUseCase,
        get_sync_status: GetSyncStatusUseCase,
        get_upstream_capabilities: GetUpstreamCapabilitiesUseCase,
    ) -> None:
        self.get_scene_snapshot = get_scene_snapshot
        self.get_location_snapshot = get_location_snapshot
        self.get_edge_timeline = get_edge_timeline
        self.get_sync_status = get_sync_status
        self.get_upstream_capabilities = get_upstream_capabilities


def get_omniverse_use_cases(settings: Settings = Depends(get_settings)) -> OmniverseUseCases:
    gateway = get_edge_cloud_omniverse_gateway()
    window_policy = WindowPolicy(settings)
    return OmniverseUseCases(
        get_scene_snapshot=GetSceneSnapshotUseCase(gateway, window_policy),
        get_location_snapshot=GetLocationSnapshotUseCase(gateway, window_policy),
        get_edge_timeline=GetEdgeTimelineUseCase(gateway, window_policy),
        get_sync_status=GetSyncStatusUseCase(gateway, settings, window_policy),
        get_upstream_capabilities=GetUpstreamCapabilitiesUseCase(settings),
    )


async def verify_omniverse_api_key(
    request: Request,
    settings: Settings = Depends(get_settings),
) -> None:
    if not settings.omniverse_api_key:
        return
    presented_api_key = request.headers.get(settings.omniverse_api_key_header)
    if presented_api_key != settings.omniverse_api_key:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid API key")
