from typing import Protocol

from app.modules.scene_sync.domain.models import SceneSyncJob


class SceneSyncScheduler(Protocol):
    async def schedule(self, scene_id: str) -> SceneSyncJob: ...


class SceneSyncJobReader(Protocol):
    async def find_by_id(self, sync_job_id: str) -> SceneSyncJob: ...


class SceneSyncJobWriter(Protocol):
    async def save(self, job: SceneSyncJob) -> SceneSyncJob: ...
