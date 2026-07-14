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
                status TEXT NOT NULL,
                sync_mode TEXT NOT NULL DEFAULT 'MANUAL',
                source_from TEXT NULL,
                source_to TEXT NULL,
                upstream_generated_at TEXT NULL,
                root_location_count INTEGER NULL,
                total_location_count INTEGER NULL,
                artifact_local_path TEXT NULL,
                published_nucleus_uri TEXT NULL,
                published_version_id TEXT NULL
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
        self._ensure_column(cursor, "scene_sync_jobs", "sync_mode", "TEXT NOT NULL DEFAULT 'MANUAL'")
        self._ensure_column(cursor, "scene_sync_jobs", "source_from", "TEXT NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "source_to", "TEXT NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "upstream_generated_at", "TEXT NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "root_location_count", "INTEGER NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "total_location_count", "INTEGER NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "artifact_local_path", "TEXT NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "published_nucleus_uri", "TEXT NULL")
        self._ensure_column(cursor, "scene_sync_jobs", "published_version_id", "TEXT NULL")
        connection.commit()

    def _ensure_column(self, cursor: sqlite3.Cursor, table_name: str, column_name: str, column_definition: str) -> None:
        columns = {
            row["name"]
            for row in cursor.execute(f"PRAGMA table_info({table_name})").fetchall()
        }
        if column_name not in columns:
            cursor.execute(f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}")
