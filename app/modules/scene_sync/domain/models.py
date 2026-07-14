from datetime import UTC, datetime

from pydantic import BaseModel


class SceneSyncJob(BaseModel):
    sync_job_id: str
    scene_id: str
    requested_at: datetime
    status: str
    sync_mode: str = "MANUAL"
    source_from: datetime | None = None
    source_to: datetime | None = None
    upstream_generated_at: datetime | None = None
    root_location_count: int | None = None
    total_location_count: int | None = None
    artifact_local_path: str | None = None
    published_nucleus_uri: str | None = None
    published_version_id: str | None = None

    @classmethod
    def scheduled(cls, sync_job_id: str, scene_id: str) -> "SceneSyncJob":
        return cls(
            sync_job_id=sync_job_id,
            scene_id=scene_id,
            requested_at=datetime.now(UTC),
            status="SCHEDULED",
        )

    @classmethod
    def completed_from_scene_snapshot(
        cls,
        sync_job_id: str,
        scene_id: str,
        source_from: datetime,
        source_to: datetime,
        upstream_generated_at: datetime,
        root_location_count: int,
        total_location_count: int,
        artifact_local_path: str | None = None,
        published_nucleus_uri: str | None = None,
        published_version_id: str | None = None,
    ) -> "SceneSyncJob":
        return cls(
            sync_job_id=sync_job_id,
            scene_id=scene_id,
            requested_at=datetime.now(UTC),
            status="COMPLETED",
            sync_mode="EDGE_CLOUD_SCENE",
            source_from=source_from,
            source_to=source_to,
            upstream_generated_at=upstream_generated_at,
            root_location_count=root_location_count,
            total_location_count=total_location_count,
            artifact_local_path=artifact_local_path,
            published_nucleus_uri=published_nucleus_uri,
            published_version_id=published_version_id,
        )
