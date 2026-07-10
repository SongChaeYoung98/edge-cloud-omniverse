from collections.abc import Mapping
import asyncio
import logging

import httpx

from app.shared.config.settings import Settings
from app.shared.http.circuit_breaker import InMemoryCircuitBreaker
from app.shared.domain.errors import BusinessError


logger = logging.getLogger("app.edge_cloud")


class EdgeCloudHttpClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.circuit_breaker = InMemoryCircuitBreaker(
            failure_threshold=settings.edge_cloud_circuit_breaker_threshold,
            reset_seconds=settings.edge_cloud_circuit_breaker_reset_seconds,
        )

    async def get_json(self, path: str, params: Mapping[str, str] | None = None) -> dict:
        if self.settings.edge_cloud_require_api_key and not self.settings.edge_cloud_api_key:
            raise BusinessError("EDGE_CLOUD_API_KEY must be configured")

        try:
            self.circuit_breaker.ensure_available()
        except RuntimeError as exc:
            raise BusinessError("Upstream edge_cloud circuit breaker is open") from exc

        headers = {}
        if self.settings.edge_cloud_api_key:
            headers[self.settings.edge_cloud_api_key_header] = self.settings.edge_cloud_api_key

        timeout = httpx.Timeout(
            connect=self.settings.edge_cloud_connect_timeout,
            read=self.settings.edge_cloud_read_timeout,
            write=self.settings.edge_cloud_read_timeout,
            pool=self.settings.edge_cloud_read_timeout,
        )

        async with httpx.AsyncClient(base_url=str(self.settings.edge_cloud_base_url), timeout=timeout) as client:
            attempt = 0
            while True:
                try:
                    response = await client.get(path, params=params, headers=headers)
                    response.raise_for_status()
                    self.circuit_breaker.mark_success()
                    return response.json()
                except httpx.HTTPStatusError as exc:
                    if exc.response.status_code >= 500 and attempt < self.settings.edge_cloud_max_retries:
                        await self._retry(path, attempt, exc)
                        attempt += 1
                        continue
                    self.circuit_breaker.mark_failure()
                    raise BusinessError(f"Upstream edge_cloud returned {exc.response.status_code}") from exc
                except (httpx.ConnectTimeout, httpx.ReadTimeout, httpx.HTTPError) as exc:
                    if attempt < self.settings.edge_cloud_max_retries:
                        await self._retry(path, attempt, exc)
                        attempt += 1
                        continue
                    self.circuit_breaker.mark_failure()
                    if isinstance(exc, httpx.ConnectTimeout):
                        raise BusinessError("Upstream edge_cloud connection timed out") from exc
                    if isinstance(exc, httpx.ReadTimeout):
                        raise BusinessError("Upstream edge_cloud read timed out") from exc
                    raise BusinessError("Upstream edge_cloud is unreachable") from exc

    async def _retry(self, path: str, attempt: int, exc: Exception) -> None:
        delay_seconds = (self.settings.edge_cloud_retry_backoff_ms / 1000) * (attempt + 1)
        logger.warning(
            "retrying edge_cloud request path=%s attempt=%s delay_seconds=%s reason=%s",
            path,
            attempt + 1,
            delay_seconds,
            exc.__class__.__name__,
        )
        await asyncio.sleep(delay_seconds)
