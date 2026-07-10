from app.modules.telemetry_projection.application.contracts import TelemetryProjector
from app.modules.telemetry_projection.domain.models import TelemetryFrame
from app.modules.telemetry_projection.domain.models import TelemetryProjection


class ProjectTelemetryUseCase:
    def __init__(self, projector: TelemetryProjector) -> None:
        self.projector = projector

    async def execute(self, frame: TelemetryFrame) -> list[TelemetryProjection]:
        return await self.projector.project(frame)
