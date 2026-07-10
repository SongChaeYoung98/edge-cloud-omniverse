from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelDto(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class AlarmSnapshotDto(CamelDto):
    alarm_log_id: int
    location_id: int
    severity: str
    triggered_at: datetime
    alarm_status: str


class EdgeDeviceSnapshotDto(CamelDto):
    edge_id: int
    location_id: int
    product_id: int
    serial_no: str
    install_date: str | None = None
    purchase_date: str | None = None
    inspection_cycle_days: int | None = None
    next_inspection_due: str | None = None
    device_status: str
    firmware_version: str | None = None


class ClassifiedStateSummaryDto(CamelDto):
    state_id: int
    edge_id: int
    raw_log_id: int
    machine_state: str
    classified_at: datetime
    end_time: datetime | None = None
    created_at: datetime


class RawDataLogSummaryDto(CamelDto):
    raw_log_id: int
    edge_id: int
    unit_id: int
    data_source: str
    start_time: datetime
    end_time: datetime | None = None


class TimeBucketCountDto(CamelDto):
    bucket_start: datetime
    count: int


class LocationNodeDto(CamelDto):
    location_id: int
    parent_id: int
    location_type: str
    location_code: str
    location_name: str
    depth: int
    active: bool
    metadata: dict[str, Any] | None = None
    edge_device: EdgeDeviceSnapshotDto | None = None
    open_alarm_count: int
    open_alarms: list[AlarmSnapshotDto]
    children: list["LocationNodeDto"]


class SceneSnapshotDto(CamelDto):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    locations: list[LocationNodeDto]


class LocationSnapshotDto(CamelDto):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    location: LocationNodeDto


class EdgeTimelineDto(CamelDto):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    edge_device: EdgeDeviceSnapshotDto
    classified_states: list[ClassifiedStateSummaryDto]
    raw_data_logs: list[RawDataLogSummaryDto]
    hourly_buckets: list[TimeBucketCountDto]


class QueryWindowDto(CamelDto):
    from_: datetime = Field(alias="from")
    to: datetime


class SyncStatusDto(CamelDto):
    checked_at: datetime
    status: str
    edge_cloud_base_url: str
    default_window: QueryWindowDto
    available_endpoints: list[str]
    upstream_health_status: str


LocationNodeDto.model_rebuild()
