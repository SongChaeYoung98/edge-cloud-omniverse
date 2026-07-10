from pathlib import Path
import sqlite3

from app.shared.config.settings import Settings


class SqliteDatabase:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self._initialized = False

    def connect(self) -> sqlite3.Connection:
        db_path = Path(self.settings.app_db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(db_path)
        connection.row_factory = sqlite3.Row
        if not self._initialized:
            self._initialize(connection)
            self._initialized = True
        return connection

    def _initialize(self, connection: sqlite3.Connection) -> None:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS scene_sync_jobs (
                sync_job_id TEXT PRIMARY KEY,
                scene_id TEXT NOT NULL,
                requested_at TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS nucleus_publish_history (
                version_id TEXT NOT NULL,
                nucleus_target_path TEXT NOT NULL,
                nucleus_uri TEXT NOT NULL,
                published_at TEXT NOT NULL
            )
            """
        )
        connection.commit()
