from typing import Protocol

from app.modules.omniverse.domain.models import EdgeTimeline
from app.modules.omniverse.domain.models import LocationSnapshot
from app.modules.omniverse.domain.models import QueryWindow
from app.modules.omniverse.domain.models import SceneSnapshot


class OmniverseReadGateway(Protocol):
    async def fetch_scene_snapshot(self, window: QueryWindow) -> SceneSnapshot: ...

    async def fetch_location_snapshot(self, location_id: int, window: QueryWindow) -> LocationSnapshot: ...

    async def fetch_edge_timeline(self, edge_id: int, window: QueryWindow) -> EdgeTimeline: ...

    async def fetch_upstream_health(self) -> dict: ...
