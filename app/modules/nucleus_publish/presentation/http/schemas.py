from datetime import datetime

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelDto(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class PublishRequest(CamelDto):
    local_scene_path: str
    nucleus_target_path: str


class PublishResultDto(CamelDto):
    version_id: str
    nucleus_uri: str
    published_at: datetime


class NucleusConnectorStatusDto(CamelDto):
    mode: str
    available: bool
    details: str
