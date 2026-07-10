from datetime import datetime

from pydantic import BaseModel


class TelemetryFrame(BaseModel):
    edge_id: int
    observed_at: datetime
    state_code: str
    quality_score: float


class TelemetryProjection(BaseModel):
    target_prim_path: str
    attribute_name: str
    value: str
