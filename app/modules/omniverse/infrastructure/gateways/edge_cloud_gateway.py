from typing import Any

from app.modules.omniverse.domain.models import EdgeTimeline, LocationSnapshot, QueryWindow, SceneSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamEdgeTimeline
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamLocationSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamSceneSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.translators import to_edge_timeline
from app.modules.omniverse.infrastructure.edge_cloud.translators import to_location_snapshot
from app.modules.omniverse.infrastructure.edge_cloud.translators import to_scene_snapshot
from app.shared.config.settings import Settings
from app.shared.http.async_client import EdgeCloudHttpClient
from app.shared.domain.errors import BusinessError


class EdgeCloudOmniverseGateway:
    def __init__(self, settings: Settings) -> None:
        self.http_client = EdgeCloudHttpClient(settings)

    async def fetch_scene_snapshot(self, window: QueryWindow) -> SceneSnapshot:
        payload = await self._get_upstream_json("/api/v1/omniverse/scene", self._window_params(window))
        return to_scene_snapshot(UpstreamSceneSnapshot.model_validate(payload))

    async def fetch_location_snapshot(self, location_id: int, window: QueryWindow) -> LocationSnapshot:
        payload = await self._get_upstream_json(
            f"/api/v1/omniverse/locations/{location_id}/snapshot",
            self._window_params(window),
        )
        return to_location_snapshot(UpstreamLocationSnapshot.model_validate(payload))

    async def fetch_edge_timeline(self, edge_id: int, window: QueryWindow) -> EdgeTimeline:
        payload = await self._get_upstream_json(
            f"/api/v1/omniverse/edges/{edge_id}/timeline",
            self._window_params(window),
        )
        return to_edge_timeline(UpstreamEdgeTimeline.model_validate(payload))

    async def fetch_upstream_health(self) -> dict:
        return await self.http_client.get_json("/actuator/health")

    def _window_params(self, window: QueryWindow) -> dict[str, str]:
        return {
            "from": window.from_.isoformat().replace("+00:00", "Z"),
            "to": window.to.isoformat().replace("+00:00", "Z"),
        }

    async def _get_upstream_json(self, path: str, params: dict[str, str] | None) -> dict:
        payload = await self.http_client.get_json(path, params=params)
        return self._unwrap(payload)

    @staticmethod
    def _unwrap(payload: dict[str, Any]) -> dict[str, Any]:
        data = payload.get("data")
        if data is None:
            raise BusinessError("Upstream edge_cloud returned an empty payload")
        return data
