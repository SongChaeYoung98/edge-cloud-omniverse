from app.modules.omniverse.domain.models import EdgeTimeline
from app.modules.omniverse.domain.models import LocationSnapshot
from app.modules.omniverse.domain.models import OmniverseAlarmSnapshot
from app.modules.omniverse.domain.models import OmniverseEdgeDeviceSnapshot
from app.modules.omniverse.domain.models import OmniverseLocationNode
from app.modules.omniverse.domain.models import QueryWindow
from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.omniverse.domain.models import SyncStatus
from app.modules.omniverse.presentation.http.schemas import AlarmSnapshotDto
from app.modules.omniverse.presentation.http.schemas import ClassifiedStateSummaryDto
from app.modules.omniverse.presentation.http.schemas import EdgeDeviceSnapshotDto
from app.modules.omniverse.presentation.http.schemas import EdgeTimelineDto
from app.modules.omniverse.presentation.http.schemas import LocationNodeDto
from app.modules.omniverse.presentation.http.schemas import LocationSnapshotDto
from app.modules.omniverse.presentation.http.schemas import QueryWindowDto
from app.modules.omniverse.presentation.http.schemas import RawDataLogSummaryDto
from app.modules.omniverse.presentation.http.schemas import SceneSnapshotDto
from app.modules.omniverse.presentation.http.schemas import SyncStatusDto
from app.modules.omniverse.presentation.http.schemas import TimeBucketCountDto


def to_scene_snapshot_dto(scene_snapshot: SceneSnapshot) -> SceneSnapshotDto:
    return SceneSnapshotDto(
        generated_at=scene_snapshot.generated_at,
        from_=scene_snapshot.from_,
        to=scene_snapshot.to,
        locations=[to_location_node_dto(location) for location in scene_snapshot.locations],
    )


def to_location_snapshot_dto(location_snapshot: LocationSnapshot) -> LocationSnapshotDto:
    return LocationSnapshotDto(
        generated_at=location_snapshot.generated_at,
        from_=location_snapshot.from_,
        to=location_snapshot.to,
        location=to_location_node_dto(location_snapshot.location),
    )


def to_edge_timeline_dto(edge_timeline: EdgeTimeline) -> EdgeTimelineDto:
    return EdgeTimelineDto(
        generated_at=edge_timeline.generated_at,
        from_=edge_timeline.from_,
        to=edge_timeline.to,
        edge_device=to_edge_device_snapshot_dto(edge_timeline.edge_device),
        classified_states=[ClassifiedStateSummaryDto.model_validate(item.model_dump()) for item in edge_timeline.classified_states],
        raw_data_logs=[RawDataLogSummaryDto.model_validate(item.model_dump()) for item in edge_timeline.raw_data_logs],
        hourly_buckets=[TimeBucketCountDto.model_validate(item.model_dump()) for item in edge_timeline.hourly_buckets],
    )


def to_sync_status_dto(sync_status: SyncStatus) -> SyncStatusDto:
    return SyncStatusDto(
        checked_at=sync_status.checked_at,
        status=sync_status.status,
        edge_cloud_base_url=sync_status.edge_cloud_base_url,
        default_window=to_query_window_dto(sync_status.default_window),
        available_endpoints=sync_status.available_endpoints,
        upstream_health_status=sync_status.upstream_health_status,
    )


def to_query_window_dto(window: QueryWindow) -> QueryWindowDto:
    return QueryWindowDto(from_=window.from_, to=window.to)


def to_location_node_dto(node: OmniverseLocationNode) -> LocationNodeDto:
    return LocationNodeDto(
        location_id=node.location_id,
        parent_id=node.parent_id,
        location_type=node.location_type,
        location_code=node.location_code,
        location_name=node.location_name,
        depth=node.depth,
        active=node.active,
        metadata=node.metadata,
        edge_device=to_edge_device_snapshot_dto(node.edge_device) if node.edge_device else None,
        open_alarm_count=node.open_alarm_count,
        open_alarms=[to_alarm_snapshot_dto(alarm) for alarm in node.open_alarms],
        children=[to_location_node_dto(child) for child in node.children],
    )


def to_edge_device_snapshot_dto(device: OmniverseEdgeDeviceSnapshot) -> EdgeDeviceSnapshotDto:
    return EdgeDeviceSnapshotDto.model_validate(device.model_dump(mode="json"))


def to_alarm_snapshot_dto(alarm: OmniverseAlarmSnapshot) -> AlarmSnapshotDto:
    return AlarmSnapshotDto.model_validate(alarm.model_dump(mode="json"))
