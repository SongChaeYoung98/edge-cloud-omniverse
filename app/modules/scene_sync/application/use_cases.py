from uuid import uuid4

from app.modules.nucleus_publish.application.use_cases import PublishToNucleusUseCase
from app.modules.omniverse.application.contracts import OmniverseReadGateway
from app.modules.omniverse.application.services import WindowPolicy
from app.modules.scene_sync.application.contracts import SceneSyncJobReader
from app.modules.scene_sync.application.contracts import SceneSyncScheduler
from app.modules.scene_sync.application.contracts import SceneSyncJobWriter
from app.modules.scene_sync.domain.models import SceneSyncJob
from app.modules.scene_sync.infrastructure.scene_artifacts import LocalSceneArtifactWriter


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


class SyncEdgeCloudSceneUseCase:
    def __init__(
        self,
        gateway: OmniverseReadGateway,
        writer: SceneSyncJobWriter,
        window_policy: WindowPolicy,
        artifact_writer: LocalSceneArtifactWriter,
        publish_to_nucleus_use_case: PublishToNucleusUseCase,
    ) -> None:
        self.gateway = gateway
        self.writer = writer
        self.window_policy = window_policy
        self.artifact_writer = artifact_writer
        self.publish_to_nucleus_use_case = publish_to_nucleus_use_case

    async def execute(self, scene_id: str, from_, to) -> SceneSyncJob:
        window = self.window_policy.resolve(from_, to)
        snapshot = await self.gateway.fetch_scene_snapshot(window)
        artifact_local_path = await self.artifact_writer.write_scene_snapshot(scene_id, snapshot)
        publish_result = await self.publish_to_nucleus_use_case.execute(
            local_scene_path=artifact_local_path,
            nucleus_target_path=f"/SceneSync/{scene_id}/{scene_id}.usda",
        )
        job = SceneSyncJob.completed_from_scene_snapshot(
            sync_job_id=str(uuid4()),
            scene_id=scene_id,
            source_from=window.from_,
            source_to=window.to,
            upstream_generated_at=snapshot.generated_at,
            root_location_count=len(snapshot.locations),
            total_location_count=self._count_nodes(snapshot.locations),
            artifact_local_path=artifact_local_path,
            published_nucleus_uri=publish_result.nucleus_uri,
            published_version_id=publish_result.version_id,
        )
        return await self.writer.save(job)

    def _count_nodes(self, nodes) -> int:
        total = 0
        for node in nodes:
            total += 1 + self._count_nodes(node.children)
        return total
