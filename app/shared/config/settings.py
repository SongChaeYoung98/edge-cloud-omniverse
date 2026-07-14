from functools import lru_cache

from pydantic import AnyHttpUrl, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "edge-cloud-omniverse"
    environment: str = "local"
    server_port: int = 8090
    app_db_path: str = "./runtime/edge_cloud_omniverse.db"

    edge_cloud_base_url: AnyHttpUrl = Field(default="http://localhost:8080")
    edge_cloud_api_key: str = ""
    edge_cloud_api_key_header: str = "X-EdgeCloud-Api-Key"
    edge_cloud_require_api_key: bool = False
    edge_cloud_connect_timeout: float = 3.0
    edge_cloud_read_timeout: float = 10.0
    edge_cloud_max_retries: int = 2
    edge_cloud_retry_backoff_ms: int = 200
    edge_cloud_circuit_breaker_threshold: int = 3
    edge_cloud_circuit_breaker_reset_seconds: int = 30

    omniverse_api_key: str = ""
    omniverse_api_key_header: str = "X-Omniverse-Api-Key"

    default_window_hours: int = 24

    telemetry_prim_path_template: str = "/World/Edges/Edge_{edge_id}"
    telemetry_state_attribute_name: str = "machineState"
    telemetry_quality_attribute_name: str = "qualityScore"
    telemetry_quality_format: str = "{quality_score:.3f}"

    nucleus_base_uri: str = "omniverse://nucleus"
    nucleus_publisher_mode: str = "mock"
    nucleus_local_mirror_root: str = "./runtime/nucleus-mirror"
    usd_default_up_axis: str = "Y"


@lru_cache
def get_settings() -> Settings:
    return Settings()
