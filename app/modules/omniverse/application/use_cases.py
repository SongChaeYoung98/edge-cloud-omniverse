from datetime import datetime

from app.modules.omniverse.application.contracts import OmniverseReadGateway
from app.modules.omniverse.application.services import WindowPolicy
from app.modules.omniverse.domain.models import EdgeTimeline
from app.modules.omniverse.domain.models import LocationSnapshot
from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.omniverse.domain.models import SyncStatus
from app.modules.omniverse.domain.models import UpstreamCapabilities
from app.shared.config.settings import Settings


class GetSceneSnapshotUseCase:
    def __init__(self, gateway: OmniverseReadGateway, window_policy: WindowPolicy) -> None:
        self.gateway = gateway
        self.window_policy = window_policy

    async def execute(self, from_: datetime | None, to: datetime | None) -> SceneSnapshot:
        return await self.gateway.fetch_scene_snapshot(self.window_policy.resolve(from_, to))


class GetLocationSnapshotUseCase:
    def __init__(self, gateway: OmniverseReadGateway, window_policy: WindowPolicy) -> None:
        self.gateway = gateway
        self.window_policy = window_policy

    async def execute(self, location_id: int, from_: datetime | None, to: datetime | None) -> LocationSnapshot:
        return await self.gateway.fetch_location_snapshot(location_id, self.window_policy.resolve(from_, to))


class GetEdgeTimelineUseCase:
    def __init__(self, gateway: OmniverseReadGateway, window_policy: WindowPolicy) -> None:
        self.gateway = gateway
        self.window_policy = window_policy

    async def execute(self, edge_id: int, from_: datetime | None, to: datetime | None) -> EdgeTimeline:
        return await self.gateway.fetch_edge_timeline(edge_id, self.window_policy.resolve(from_, to))


class GetSyncStatusUseCase:
    def __init__(self, gateway: OmniverseReadGateway, settings: Settings, window_policy: WindowPolicy) -> None:
        self.gateway = gateway
        self.settings = settings
        self.window_policy = window_policy

    async def execute(self) -> SyncStatus:
        upstream_health = await self.gateway.fetch_upstream_health()
        upstream_health_status = str(upstream_health.get("status", "UNKNOWN"))
        return SyncStatus.build(
            edge_cloud_base_url=str(self.settings.edge_cloud_base_url),
            default_window=self.window_policy.resolve(None, None),
            upstream_health_status=upstream_health_status,
        )


class GetUpstreamCapabilitiesUseCase:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def execute(self) -> UpstreamCapabilities:
        return UpstreamCapabilities(
            edge_cloud_base_url=str(self.settings.edge_cloud_base_url),
            auth_header_name=self.settings.edge_cloud_api_key_header,
            required_upstream_endpoints=[
                "/api/v1/omniverse/scene",
                "/api/v1/omniverse/locations/{locationId}/snapshot",
                "/api/v1/omniverse/edges/{edgeId}/timeline",
            ],
            supports_scene_snapshot=True,
            supports_location_snapshot=True,
            supports_edge_timeline=True,
        )
