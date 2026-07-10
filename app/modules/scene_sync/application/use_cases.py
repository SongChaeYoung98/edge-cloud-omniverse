from app.modules.scene_sync.application.contracts import SceneSyncJobReader
from app.modules.scene_sync.application.contracts import SceneSyncScheduler
from app.modules.scene_sync.domain.models import SceneSyncJob


class ScheduleSceneSyncUseCase:
    def __init__(self, scheduler: SceneSyncScheduler) -> None:
        self.scheduler = scheduler

    async def execute(self, scene_id: str) -> SceneSyncJob:
        return await self.scheduler.schedule(scene_id)


class GetSceneSyncJobUseCase:
    def __init__(self, reader: SceneSyncJobReader) -> None:
        self.reader = reader

    async def execute(self, sync_job_id: str) -> SceneSyncJob:
        return await self.reader.find_by_id(sync_job_id)
