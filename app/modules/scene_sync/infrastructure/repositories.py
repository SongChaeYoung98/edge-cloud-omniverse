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
                INSERT INTO scene_sync_jobs(
                    sync_job_id,
                    scene_id,
                    requested_at,
                    status,
                    sync_mode,
                    source_from,
                    source_to,
                    upstream_generated_at,
                    root_location_count,
                    total_location_count,
                    artifact_local_path,
                    published_nucleus_uri,
                    published_version_id
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    job.sync_job_id,
                    job.scene_id,
                    job.requested_at.isoformat(),
                    job.status,
                    job.sync_mode,
                    job.source_from.isoformat() if job.source_from else None,
                    job.source_to.isoformat() if job.source_to else None,
                    job.upstream_generated_at.isoformat() if job.upstream_generated_at else None,
                    job.root_location_count,
                    job.total_location_count,
                    job.artifact_local_path,
                    job.published_nucleus_uri,
                    job.published_version_id,
                ),
            )
            connection.commit()
        return job

    async def find_by_id(self, sync_job_id: str) -> SceneSyncJob:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT sync_job_id, scene_id, requested_at, status
                     , sync_mode, source_from, source_to, upstream_generated_at
                     , root_location_count, total_location_count
                     , artifact_local_path, published_nucleus_uri, published_version_id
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
            sync_mode=row["sync_mode"],
            source_from=datetime.fromisoformat(row["source_from"]) if row["source_from"] else None,
            source_to=datetime.fromisoformat(row["source_to"]) if row["source_to"] else None,
            upstream_generated_at=datetime.fromisoformat(row["upstream_generated_at"]) if row["upstream_generated_at"] else None,
            root_location_count=row["root_location_count"],
            total_location_count=row["total_location_count"],
            artifact_local_path=row["artifact_local_path"],
            published_nucleus_uri=row["published_nucleus_uri"],
            published_version_id=row["published_version_id"],
        )
