from datetime import UTC, datetime

from pydantic import BaseModel


class SceneSyncJob(BaseModel):
    sync_job_id: str
    scene_id: str
    requested_at: datetime
    status: str

    @classmethod
    def scheduled(cls, sync_job_id: str, scene_id: str) -> "SceneSyncJob":
        return cls(
            sync_job_id=sync_job_id,
            scene_id=scene_id,
            requested_at=datetime.now(UTC),
            status="SCHEDULED",
        )
