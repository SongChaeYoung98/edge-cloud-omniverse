from datetime import UTC, datetime
from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.modules.nucleus_publish.presentation.http.dependencies import get_nucleus_connector
from app.modules.nucleus_publish.presentation.http.dependencies import get_publish_history_repository
from app.modules.scene_sync.presentation.http.dependencies import get_scene_sync_job_repository
from app.shared.config.settings import get_settings


client = TestClient(app)


def setup_function(function) -> None:
    settings = get_settings()
    settings.app_db_path = f"./runtime/{function.__name__}.db"
    settings.nucleus_publisher_mode = "mock"
    db_path = Path(settings.app_db_path)
    if db_path.exists():
        db_path.unlink()
    get_scene_sync_job_repository.cache_clear()
    get_publish_history_repository.cache_clear()
    get_nucleus_connector.cache_clear()


def test_scene_sync_job_can_be_scheduled():
    response = client.post("/api/v1/scene-sync/jobs", json={"sceneId": "plant-a-main"})

    assert response.status_code == 200
    assert response.json()["data"]["sceneId"] == "plant-a-main"
    assert response.json()["data"]["status"] == "SCHEDULED"

    sync_job_id = response.json()["data"]["syncJobId"]
    lookup = client.get(f"/api/v1/scene-sync/jobs/{sync_job_id}")

    assert lookup.status_code == 200
    assert lookup.json()["data"]["syncJobId"] == sync_job_id


def test_telemetry_frame_projects_into_prim_attributes():
    response = client.post(
        "/api/v1/telemetry/project",
        json={
            "edgeId": 101,
            "observedAt": datetime(2026, 7, 10, 0, 0, tzinfo=UTC).isoformat().replace("+00:00", "Z"),
            "stateCode": "RUNNING",
            "qualityScore": 0.987,
        },
    )

    assert response.status_code == 200
    assert response.json()["data"][0]["targetPrimPath"] == "/World/Edges/Edge_101"
    assert response.json()["data"][0]["attributeName"] == "machineState"
    assert response.json()["data"][0]["value"] == "RUNNING"


def test_publish_request_returns_nucleus_uri():
    response = client.post(
        "/api/v1/nucleus/publish",
        json={
            "localScenePath": "C:/scenes/plant_a.usd",
            "nucleusTargetPath": "/Projects/PlantA/plant_a.usd",
        },
    )

    assert response.status_code == 200
    assert response.json()["data"]["nucleusUri"] == "omniverse://nucleus/Projects/PlantA/plant_a.usd"
    assert response.json()["data"]["versionId"] == "v0001"

    second = client.post(
        "/api/v1/nucleus/publish",
        json={
            "localScenePath": "C:/scenes/plant_a.usd",
            "nucleusTargetPath": "/Projects/PlantA/plant_a.usd",
        },
    )

    assert second.status_code == 200
    assert second.json()["data"]["versionId"] == "v0002"
