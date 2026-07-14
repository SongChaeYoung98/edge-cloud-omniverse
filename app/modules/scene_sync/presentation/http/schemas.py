from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelDto(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class ScheduleSceneSyncRequest(CamelDto):
    scene_id: str


class SyncEdgeCloudSceneRequest(CamelDto):
    scene_id: str
    from_: datetime | None = Field(default=None, alias="from")
    to: datetime | None = None


class SceneSyncJobDto(CamelDto):
    sync_job_id: str
    scene_id: str
    requested_at: datetime
    status: str
    sync_mode: str
    source_from: datetime | None = None
    source_to: datetime | None = None
    upstream_generated_at: datetime | None = None
    root_location_count: int | None = None
    total_location_count: int | None = None
    artifact_local_path: str | None = None
    published_nucleus_uri: str | None = None
    published_version_id: str | None = None
