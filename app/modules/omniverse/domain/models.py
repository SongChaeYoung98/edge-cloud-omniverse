from datetime import UTC, date, datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


def to_camel(value: str) -> str:
    parts = value.split("_")
    return parts[0] + "".join(part.capitalize() for part in parts[1:])


class CamelModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True, alias_generator=to_camel, protected_namespaces=())


class OmniverseAlarmSnapshot(CamelModel):
    alarm_log_id: int
    location_id: int
    severity: str
    triggered_at: datetime
    alarm_status: str


class OmniverseEdgeDeviceSnapshot(CamelModel):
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


class ClassifiedStateSummary(CamelModel):
    state_id: int
    edge_id: int
    raw_log_id: int
    machine_state: str
    classified_at: datetime
    end_time: datetime | None = None
    created_at: datetime


class RawDataLogSummary(CamelModel):
    raw_log_id: int
    edge_id: int
    unit_id: int
    data_source: str
    start_time: datetime
    end_time: datetime | None = None


class TimeBucketCount(CamelModel):
    bucket_start: datetime
    count: int


class OmniverseLocationNode(CamelModel):
    location_id: int
    parent_id: int
    location_type: str
    location_code: str
    location_name: str
    depth: int
    active: bool
    metadata: dict[str, Any] | None = None
    edge_device: OmniverseEdgeDeviceSnapshot | None = None
    open_alarm_count: int
    open_alarms: list[OmniverseAlarmSnapshot]
    children: list["OmniverseLocationNode"]


class SceneSnapshot(CamelModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    locations: list[OmniverseLocationNode]


class LocationSnapshot(CamelModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    location: OmniverseLocationNode


class EdgeTimeline(CamelModel):
    generated_at: datetime
    from_: datetime = Field(alias="from")
    to: datetime
    edge_device: OmniverseEdgeDeviceSnapshot
    classified_states: list[ClassifiedStateSummary]
    raw_data_logs: list[RawDataLogSummary]
    hourly_buckets: list[TimeBucketCount]


class QueryWindow(CamelModel):
    from_: datetime = Field(alias="from")
    to: datetime


class SyncStatus(CamelModel):
    checked_at: datetime
    status: str
    edge_cloud_base_url: str
    default_window: QueryWindow
    available_endpoints: list[str]
    upstream_health_status: str

    @classmethod
    def build(
        cls,
        edge_cloud_base_url: str,
        default_window: QueryWindow,
        upstream_health_status: str,
    ) -> "SyncStatus":
        return cls(
            checked_at=datetime.now(UTC),
            status="UP" if upstream_health_status.upper() == "UP" else "DEGRADED",
            edge_cloud_base_url=edge_cloud_base_url,
            default_window=default_window,
            available_endpoints=[
                "/api/v1/omniverse/scene",
                "/api/v1/omniverse/locations/{locationId}/snapshot",
                "/api/v1/omniverse/edges/{edgeId}/timeline",
                "/api/v1/omniverse/sync/status",
            ],
            upstream_health_status=upstream_health_status,
        )


class UpstreamCapabilities(CamelModel):
    edge_cloud_base_url: str
    auth_header_name: str
    required_upstream_endpoints: list[str]
    supports_scene_snapshot: bool
    supports_location_snapshot: bool
    supports_edge_timeline: bool


OmniverseLocationNode.model_rebuild()
