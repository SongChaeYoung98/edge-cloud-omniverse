from fastapi import Depends

from functools import lru_cache

from app.modules.scene_sync.application.use_cases import GetSceneSyncJobUseCase
from app.modules.scene_sync.application.use_cases import ScheduleSceneSyncUseCase
from app.modules.scene_sync.infrastructure.repositories import SqliteSceneSyncJobRepository
from app.modules.scene_sync.infrastructure.schedulers import InMemorySceneSyncScheduler
from app.shared.config.settings import get_settings
from app.shared.db.sqlite import SqliteDatabase


@lru_cache
def get_scene_sync_job_repository() -> SqliteSceneSyncJobRepository:
    return SqliteSceneSyncJobRepository(SqliteDatabase(get_settings()))


def get_schedule_scene_sync_use_case() -> ScheduleSceneSyncUseCase:
    repository = get_scene_sync_job_repository()
    return ScheduleSceneSyncUseCase(scheduler=InMemorySceneSyncScheduler(repository=repository))


def get_scene_sync_job_use_case() -> GetSceneSyncJobUseCase:
    return GetSceneSyncJobUseCase(reader=get_scene_sync_job_repository())
