from app.modules.omniverse.domain.models import ClassifiedStateSummary
from app.modules.omniverse.domain.models import EdgeTimeline
from app.modules.omniverse.domain.models import LocationSnapshot
from app.modules.omniverse.domain.models import OmniverseAlarmSnapshot
from app.modules.omniverse.domain.models import OmniverseEdgeDeviceSnapshot
from app.modules.omniverse.domain.models import OmniverseLocationNode
from app.modules.omniverse.domain.models import RawDataLogSummary
from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.omniverse.domain.models import TimeBucketCount
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamAlarmSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamEdgeDeviceSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamEdgeTimeline
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamLocationNode
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamLocationSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamSceneSnapshot


def to_scene_snapshot(source: UpstreamSceneSnapshot) -> SceneSnapshot:
    return SceneSnapshot(
        generated_at=source.generated_at,
        from_=source.from_,
        to=source.to,
        locations=[to_location_node(item) for item in source.locations],
    )


def to_location_snapshot(source: UpstreamLocationSnapshot) -> LocationSnapshot:
    return LocationSnapshot(
        generated_at=source.generated_at,
        from_=source.from_,
        to=source.to,
        location=to_location_node(source.location),
    )


def to_edge_timeline(source: UpstreamEdgeTimeline) -> EdgeTimeline:
    return EdgeTimeline(
        generated_at=source.generated_at,
        from_=source.from_,
        to=source.to,
        edge_device=to_edge_device_snapshot(source.edge_device),
        classified_states=[
            ClassifiedStateSummary.model_validate(item.model_dump())
            for item in source.classified_states
        ],
        raw_data_logs=[
            RawDataLogSummary.model_validate(item.model_dump())
            for item in source.raw_data_logs
        ],
        hourly_buckets=[
            TimeBucketCount.model_validate(item.model_dump())
            for item in source.hourly_buckets
        ],
    )


def to_location_node(source: UpstreamLocationNode) -> OmniverseLocationNode:
    return OmniverseLocationNode(
        location_id=source.location_id,
        parent_id=source.parent_id,
        location_type=source.location_type,
        location_code=source.location_code,
        location_name=source.location_name,
        depth=source.depth,
        active=source.active,
        metadata=source.metadata,
        edge_device=to_edge_device_snapshot(source.edge_device) if source.edge_device else None,
        open_alarm_count=source.open_alarm_count,
        open_alarms=[to_alarm_snapshot(item) for item in source.open_alarms],
        children=[to_location_node(item) for item in source.children],
    )


def to_edge_device_snapshot(source: UpstreamEdgeDeviceSnapshot) -> OmniverseEdgeDeviceSnapshot:
    return OmniverseEdgeDeviceSnapshot.model_validate(source.model_dump())


def to_alarm_snapshot(source: UpstreamAlarmSnapshot) -> OmniverseAlarmSnapshot:
    return OmniverseAlarmSnapshot.model_validate(source.model_dump())
