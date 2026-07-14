from datetime import UTC
from datetime import date
from datetime import datetime

from fastapi.testclient import TestClient

from app.main import app
from app.modules.omniverse.domain.models import OmniverseEdgeDeviceSnapshot
from app.modules.omniverse.domain.models import OmniverseLocationNode
from app.modules.omniverse.domain.models import QueryWindow
from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.omniverse.domain.models import SyncStatus
from app.modules.omniverse.domain.models import UpstreamCapabilities
from app.modules.omniverse.presentation.http.dependencies import get_omniverse_use_cases
from app.modules.omniverse.presentation.http.mappers import to_scene_snapshot_dto
from app.shared.config.settings import get_settings


class StubSceneUseCase:
    async def execute(self, from_, to):
        return SceneSnapshot(
            generated_at=datetime(2026, 7, 10, 0, 5, tzinfo=UTC),
            from_=from_ or datetime(2026, 7, 9, 0, 0, tzinfo=UTC),
            to=to or datetime(2026, 7, 10, 0, 0, tzinfo=UTC),
            locations=[],
        )

class StubLocationUseCase:
    async def execute(self, location_id, from_, to):
        raise AssertionError("not used")

class StubTimelineUseCase:
    async def execute(self, edge_id, from_, to):
        raise AssertionError("not used")

class StubSyncUseCase:
    async def execute(self):
        return SyncStatus(
            checked_at=datetime(2026, 7, 10, 0, 5, tzinfo=UTC),
            status="UP",
            edge_cloud_base_url="http://localhost:8080",
            default_window=QueryWindow(
                from_=datetime(2026, 7, 9, 0, 0, tzinfo=UTC),
                to=datetime(2026, 7, 10, 0, 0, tzinfo=UTC),
            ),
            available_endpoints=["/api/v1/omniverse/scene"],
            upstream_health_status="UP",
        )


class StubCapabilitiesUseCase:
    async def execute(self):
        return UpstreamCapabilities(
            edge_cloud_base_url="http://localhost:8080",
            auth_header_name="X-EdgeCloud-Api-Key",
            required_upstream_endpoints=[
                "/api/v1/omniverse/scene",
                "/api/v1/omniverse/locations/{locationId}/snapshot",
                "/api/v1/omniverse/edges/{edgeId}/timeline",
            ],
            supports_scene_snapshot=True,
            supports_location_snapshot=True,
            supports_edge_timeline=True,
        )


class StubUseCases:
    def __init__(self):
        self.get_scene_snapshot = StubSceneUseCase()
        self.get_location_snapshot = StubLocationUseCase()
        self.get_edge_timeline = StubTimelineUseCase()
        self.get_sync_status = StubSyncUseCase()
        self.get_upstream_capabilities = StubCapabilitiesUseCase()


def override_use_cases():
    return StubUseCases()


def test_scene_endpoint_returns_wrapped_response():
    app.dependency_overrides[get_omniverse_use_cases] = override_use_cases
    client = TestClient(app)

    response = client.get(
        "/api/v1/omniverse/scene",
        params={"from": "2026-07-09T00:00:00Z", "to": "2026-07-10T00:00:00Z"},
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert response.json()["data"]["locations"] == []
    assert "X-Request-Id" in response.headers

    app.dependency_overrides.clear()


def test_sync_status_endpoint_returns_upstream_state():
    app.dependency_overrides[get_omniverse_use_cases] = override_use_cases
    client = TestClient(app)

    response = client.get("/api/v1/omniverse/sync/status")

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "UP"
    assert response.json()["data"]["upstreamHealthStatus"] == "UP"

    app.dependency_overrides.clear()


def test_upstream_capabilities_endpoint_reports_edge_cloud_contract():
    app.dependency_overrides[get_omniverse_use_cases] = override_use_cases
    client = TestClient(app)

    response = client.get("/api/v1/omniverse/upstream/capabilities")

    assert response.status_code == 200
    assert response.json()["data"]["authHeaderName"] == "X-EdgeCloud-Api-Key"
    assert response.json()["data"]["supportsSceneSnapshot"] is True
    assert "/api/v1/omniverse/edges/{edgeId}/timeline" in response.json()["data"]["requiredUpstreamEndpoints"]

    app.dependency_overrides.clear()


def test_api_key_is_required_when_configured():
    settings = get_settings()
    original = settings.omniverse_api_key
    settings.omniverse_api_key = "secret"
    app.dependency_overrides[get_omniverse_use_cases] = override_use_cases
    client = TestClient(app)

    response = client.get("/api/v1/omniverse/sync/status")
    authorized = client.get("/api/v1/omniverse/sync/status", headers={"X-Omniverse-Api-Key": "secret"})

    assert response.status_code == 401
    assert authorized.status_code == 200

    settings.omniverse_api_key = original
    app.dependency_overrides.clear()


def test_health_endpoint_reports_runtime_metadata():
    client = TestClient(app)
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json()["data"]["status"] == "UP"
    assert response.json()["data"]["service"] == "edge-cloud-omniverse"


def test_mapper_keeps_domain_and_transport_separate():
    scene = SceneSnapshot(
        generated_at=datetime(2026, 7, 10, 0, 5, tzinfo=UTC),
        from_=datetime(2026, 7, 9, 0, 0, tzinfo=UTC),
        to=datetime(2026, 7, 10, 0, 0, tzinfo=UTC),
        locations=[
            OmniverseLocationNode(
                location_id=1,
                parent_id=1,
                location_type="PLANT",
                location_code="PLANT-01",
                location_name="Plant A",
                depth=0,
                active=True,
                metadata={"usdPath": "/World/PlantA"},
                edge_device=OmniverseEdgeDeviceSnapshot(
                    edge_id=100,
                    location_id=1,
                    product_id=200,
                    serial_no="EDGE-0001",
                    install_date=date(2026, 6, 1),
                    purchase_date=date(2026, 5, 20),
                    inspection_cycle_days=30,
                    next_inspection_due=date(2026, 7, 1),
                    device_status="ACTIVE",
                    firmware_version="1.0.3",
                ),
                open_alarm_count=0,
                open_alarms=[],
                children=[],
            )
        ],
    )

    dto = to_scene_snapshot_dto(scene)

    assert dto.locations[0].edge_device is not None
    assert dto.model_dump(by_alias=True)["locations"][0]["edgeDevice"]["serialNo"] == "EDGE-0001"
