import asyncio

from app.shared.config.settings import Settings
from app.shared.domain.errors import BusinessError
from app.shared.http.async_client import EdgeCloudHttpClient


def test_edge_cloud_http_client_requires_api_key_when_policy_enabled():
    settings = Settings(
        edge_cloud_require_api_key=True,
        edge_cloud_api_key="",
    )
    client = EdgeCloudHttpClient(settings)

    try:
        asyncio.run(client.get_json("/api/v1/omniverse/scene"))
    except BusinessError as exc:
        assert "EDGE_CLOUD_API_KEY must be configured" in str(exc)
    else:
        raise AssertionError("Expected BusinessError to be raised")
