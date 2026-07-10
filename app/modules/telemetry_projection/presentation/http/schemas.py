from datetime import datetime

from pydantic import BaseModel, ConfigDict


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelDto(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class TelemetryFrameRequest(CamelDto):
    edge_id: int
    observed_at: datetime
    state_code: str
    quality_score: float


class TelemetryProjectionDto(CamelDto):
    target_prim_path: str
    attribute_name: str
    value: str
