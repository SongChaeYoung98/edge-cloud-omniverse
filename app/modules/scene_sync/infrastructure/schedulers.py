from uuid import uuid4

from app.modules.scene_sync.application.contracts import SceneSyncScheduler
from app.modules.scene_sync.application.contracts import SceneSyncJobWriter
from app.modules.scene_sync.domain.models import SceneSyncJob


class InMemorySceneSyncScheduler(SceneSyncScheduler):
    def __init__(self, repository: SceneSyncJobWriter) -> None:
        self.repository = repository

    async def schedule(self, scene_id: str) -> SceneSyncJob:
        job = SceneSyncJob.scheduled(sync_job_id=str(uuid4()), scene_id=scene_id)
        return await self.repository.save(job)
