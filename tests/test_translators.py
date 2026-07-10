from datetime import UTC
from datetime import date
from datetime import datetime

from app.modules.omniverse.infrastructure.edge_cloud.contracts import UpstreamSceneSnapshot
from app.modules.omniverse.infrastructure.edge_cloud.translators import to_scene_snapshot


def test_upstream_scene_snapshot_translates_into_canonical_domain_model():
    upstream = UpstreamSceneSnapshot.model_validate(
        {
            "generatedAt": "2026-07-10T00:05:00Z",
            "from": "2026-07-09T00:00:00Z",
            "to": "2026-07-10T00:00:00Z",
            "locations": [
                {
                    "locationId": 1,
                    "parentId": 1,
                    "locationType": "PLANT",
                    "locationCode": "PLANT-01",
                    "locationName": "Plant A",
                    "depth": 0,
                    "active": True,
                    "metadata": {"usdPath": "/World/PlantA"},
                    "edgeDevice": {
                        "edgeId": 100,
                        "locationId": 1,
                        "productId": 200,
                        "serialNo": "EDGE-0001",
                        "installDate": "2026-06-01",
                        "purchaseDate": "2026-05-20",
                        "inspectionCycleDays": 30,
                        "nextInspectionDue": "2026-07-01",
                        "deviceStatus": "ACTIVE",
                        "firmwareVersion": "1.0.3",
                    },
                    "openAlarmCount": 0,
                    "openAlarms": [],
                    "children": [],
                }
            ],
        }
    )

    scene = to_scene_snapshot(upstream)

    assert scene.generated_at == datetime(2026, 7, 10, 0, 5, tzinfo=UTC)
    assert scene.locations[0].edge_device is not None
    assert scene.locations[0].edge_device.install_date == date(2026, 6, 1)
    assert scene.locations[0].metadata == {"usdPath": "/World/PlantA"}
