from datetime import datetime

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelDto(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class ScheduleSceneSyncRequest(CamelDto):
    scene_id: str


class SceneSyncJobDto(CamelDto):
    sync_job_id: str
    scene_id: str
    requested_at: datetime
    status: str
