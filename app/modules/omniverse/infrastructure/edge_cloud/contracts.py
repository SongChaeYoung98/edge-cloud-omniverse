from datetime import date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelUpstreamModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class UpstreamAlarmSnapshot(CamelUpstreamModel):
    alarm_log_id: int
    location_id: int
    severity: str
    triggered_at: datetime
    alarm_status: str


class UpstreamEdgeDeviceSnapshot(CamelUpstreamModel):
    edge_id: int
    location_id: int
    product_id: int
    serial_no: str
    install_date: date | None = None
    purchase_date: date | None = None
    inspection_cycle_days: int | None = None
    next_inspection_due: date | None = None
    device_status: str
    firmware_version: str | None = None


class UpstreamClassifiedStateSummary(CamelUpstreamModel):
    state_id: int
    edge_id: int
    raw_log_id: int
    machine_state: str
    classified_at: datetime
    end_time: datetime | None = None
    created_at: datetime


class UpstreamRawDataLogSummary(CamelUpstreamModel):
    raw_log_id: int
    edge_id: int
    unit_id: int
    data_source: str
    start_time: datetime
    end_time: datetime | None = None


class UpstreamTimeBucketCount(CamelUpstreamModel):
    bucket_start: datetime
    count: int


class UpstreamLocationNode(CamelUpstreamModel):
    location_id: int
    parent_id: int
    location_type: str
    location_code: str
    location_name: str
    depth: int
    active: bool
    metadata: dict[str, Any] | None = None
    edge_device: UpstreamEdgeDeviceSnapshot | None = None
    open_alarm_count: int
    open_alarms: list[UpstreamAlarmSnapshot]
    children: list["UpstreamLocationNode"]


class UpstreamSceneSnapshot(CamelUpstreamModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    locations: list[UpstreamLocationNode]


class UpstreamLocationSnapshot(CamelUpstreamModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    location: UpstreamLocationNode


class UpstreamEdgeTimeline(CamelUpstreamModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    edge_device: UpstreamEdgeDeviceSnapshot
    classified_states: list[UpstreamClassifiedStateSummary]
    raw_data_logs: list[UpstreamRawDataLogSummary]
    hourly_buckets: list[UpstreamTimeBucketCount]


UpstreamLocationNode.model_rebuild()
