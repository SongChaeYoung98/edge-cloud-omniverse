from datetime import datetime

from app.modules.nucleus_publish.domain.models import PublishResult
from app.shared.db.sqlite import SqliteDatabase


class SqlitePublishHistoryRepository:
    def __init__(self, database: SqliteDatabase) -> None:
        self.database = database

    async def append(self, target_path: str, result: PublishResult) -> PublishResult:
        with self.database.connect() as connection:
            connection.execute(
                """
                INSERT INTO nucleus_publish_history(version_id, nucleus_target_path, nucleus_uri, published_at)
                VALUES (?, ?, ?, ?)
                """,
                (result.version_id, target_path, result.nucleus_uri, result.published_at.isoformat()),
            )
            connection.commit()
        return result

    async def count_versions(self, target_path: str) -> int:
        with self.database.connect() as connection:
            row = connection.execute(
                """
                SELECT COUNT(*) AS version_count
                FROM nucleus_publish_history
                WHERE nucleus_target_path = ?
                """,
                (target_path,),
            ).fetchone()
        return int(row["version_count"])
