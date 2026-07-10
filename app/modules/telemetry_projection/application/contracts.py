from typing import Protocol

from app.modules.telemetry_projection.domain.models import TelemetryFrame
from app.modules.telemetry_projection.domain.models import TelemetryProjection


class TelemetryProjector(Protocol):
    async def project(self, frame: TelemetryFrame) -> list[TelemetryProjection]: ...
