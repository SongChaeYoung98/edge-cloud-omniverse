from fastapi import Depends

from functools import lru_cache

from app.modules.scene_sync.application.use_cases import GetSceneSyncJobUseCase
from app.modules.scene_sync.application.use_cases import ScheduleSceneSyncUseCase
from app.modules.scene_sync.application.use_cases import SyncEdgeCloudSceneUseCase
from app.modules.scene_sync.infrastructure.repositories import SqliteSceneSyncJobRepository
from app.modules.scene_sync.infrastructure.schedulers import InMemorySceneSyncScheduler
from app.modules.omniverse.application.services import WindowPolicy
from app.modules.omniverse.presentation.http.dependencies import get_edge_cloud_omniverse_gateway
from app.modules.nucleus_publish.presentation.http.dependencies import get_publish_to_nucleus_use_case
from app.shared.config.settings import get_settings
from app.shared.db.sqlite import SqliteDatabase
from app.modules.scene_sync.infrastructure.scene_artifacts import LocalSceneArtifactWriter


@lru_cache
def get_scene_sync_job_repository() -> SqliteSceneSyncJobRepository:
    return SqliteSceneSyncJobRepository(SqliteDatabase(get_settings()))


def get_schedule_scene_sync_use_case() -> ScheduleSceneSyncUseCase:
    repository = get_scene_sync_job_repository()
    return ScheduleSceneSyncUseCase(scheduler=InMemorySceneSyncScheduler(repository=repository))


def get_scene_sync_job_use_case() -> GetSceneSyncJobUseCase:
    return GetSceneSyncJobUseCase(reader=get_scene_sync_job_repository())


def get_sync_edge_cloud_scene_use_case() -> SyncEdgeCloudSceneUseCase:
    settings = get_settings()
    return SyncEdgeCloudSceneUseCase(
        gateway=get_edge_cloud_omniverse_gateway(),
        writer=get_scene_sync_job_repository(),
        window_policy=WindowPolicy(settings),
        artifact_writer=LocalSceneArtifactWriter(settings),
        publish_to_nucleus_use_case=get_publish_to_nucleus_use_case(),
    )
