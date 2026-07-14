import asyncio

from datetime import UTC, datetime
from pathlib import Path

from app.modules.nucleus_publish.application.use_cases import PublishToNucleusUseCase
from app.modules.nucleus_publish.domain.models import PublishResult
from app.modules.omniverse.application.services import WindowPolicy
from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.scene_sync.application.use_cases import SyncEdgeCloudSceneUseCase
from app.modules.scene_sync.infrastructure.repositories import SqliteSceneSyncJobRepository
from app.modules.scene_sync.infrastructure.scene_artifacts import LocalSceneArtifactWriter
from app.shared.config.settings import Settings
from app.shared.db.sqlite import SqliteDatabase


class StubGateway:
    async def fetch_scene_snapshot(self, window):
        return SceneSnapshot(
            generated_at=datetime(2026, 7, 10, 0, 5, tzinfo=UTC),
            from_=window.from_,
            to=window.to,
            locations=[],
        )


class StubPublisher:
    async def publish(self, artifact):
        return PublishResult(
            version_id="v0001",
            nucleus_uri=f"omniverse://nucleus{artifact.nucleus_target_path}",
            published_at=datetime(2026, 7, 10, 0, 6, tzinfo=UTC),
        )


def test_sync_edge_cloud_scene_use_case_writes_artifact_and_publish_metadata(tmp_path):
    settings = Settings(app_db_path=str(tmp_path / "workflow.db"))
    repository = SqliteSceneSyncJobRepository(SqliteDatabase(settings))
    use_case = SyncEdgeCloudSceneUseCase(
        gateway=StubGateway(),
        writer=repository,
        window_policy=WindowPolicy(settings),
        artifact_writer=LocalSceneArtifactWriter(settings),
        publish_to_nucleus_use_case=PublishToNucleusUseCase(StubPublisher()),
    )

    job = asyncio.run(
        use_case.execute(
            scene_id="plant-a-main",
            from_=datetime(2026, 7, 9, 0, 0, tzinfo=UTC),
            to=datetime(2026, 7, 10, 0, 0, tzinfo=UTC),
        )
    )

    assert job.status == "COMPLETED"
    assert job.sync_mode == "EDGE_CLOUD_SCENE"
    assert job.published_version_id == "v0001"
    assert job.published_nucleus_uri == "omniverse://nucleus/SceneSync/plant-a-main/plant-a-main.usda"
    assert job.artifact_local_path is not None
    assert Path(job.artifact_local_path).exists()
    assert job.artifact_local_path.endswith(".usda")
    assert '#usda 1.0' in Path(job.artifact_local_path).read_text(encoding="utf-8")
