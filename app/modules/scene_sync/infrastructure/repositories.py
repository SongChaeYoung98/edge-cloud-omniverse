from datetime import datetime

from app.modules.scene_sync.domain.models import SceneSyncJob
from app.shared.db.sqlite import SqliteDatabase
from app.shared.domain.errors import BusinessError


class SqliteSceneSyncJobRepository:
    def __init__(self, database: SqliteDatabase) -> None:
        self.database = database

    async def save(self, job: SceneSyncJob) -> SceneSyncJob:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO scene_sync_jobs(sync_job_id, scene_id, requested_at, status)
                VALUES (?, ?, ?, ?)
                """,
                (job.sync_job_id, job.scene_id, job.requested_at.isoformat(), job.status),
            )
            connection.commit()
        return job

    async def find_by_id(self, sync_job_id: str) -> SceneSyncJob:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT sync_job_id, scene_id, requested_at, status
                FROM scene_sync_jobs
                WHERE sync_job_id = ?
                """,
                (sync_job_id,),
            ).fetchone()
        if row is None:
            raise BusinessError("Scene sync job does not exist")
        return SceneSyncJob(
            sync_job_id=row["sync_job_id"],
            scene_id=row["scene_id"],
            requested_at=datetime.fromisoformat(row["requested_at"]),
            status=row["status"],
        )
