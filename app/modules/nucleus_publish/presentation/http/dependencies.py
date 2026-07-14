from functools import lru_cache

from app.modules.nucleus_publish.application.use_cases_diagnostics import GetNucleusConnectorStatusUseCase
from app.modules.nucleus_publish.application.use_cases import PublishToNucleusUseCase
from app.modules.nucleus_publish.domain.policies import IncrementalVersionPolicy
from app.modules.nucleus_publish.infrastructure.connectors import FilesystemMirrorNucleusConnector
from app.modules.nucleus_publish.infrastructure.connectors import MockNucleusConnector
from app.modules.nucleus_publish.infrastructure.connectors import OmniClientNucleusConnector
from app.modules.nucleus_publish.infrastructure.publishers import ConfigurableNucleusPublisher
from app.modules.nucleus_publish.infrastructure.repositories import SqlitePublishHistoryRepository
from app.shared.config.settings import get_settings
from app.shared.db.sqlite import SqliteDatabase


@lru_cache
def get_publish_history_repository() -> SqlitePublishHistoryRepository:
    return SqlitePublishHistoryRepository(SqliteDatabase(get_settings()))


@lru_cache
def get_nucleus_connector():
    settings = get_settings()
    if settings.nucleus_publisher_mode == "omni_client":
        return OmniClientNucleusConnector(settings)
    if settings.nucleus_publisher_mode == "filesystem":
        return FilesystemMirrorNucleusConnector(settings)
    return MockNucleusConnector(settings)


def get_publish_to_nucleus_use_case() -> PublishToNucleusUseCase:
    return PublishToNucleusUseCase(
        publisher=ConfigurableNucleusPublisher(
            settings=get_settings(),
            history_repository=get_publish_history_repository(),
            version_policy=IncrementalVersionPolicy(),
            connector=get_nucleus_connector(),
        )
    )


def get_nucleus_connector_status_use_case() -> GetNucleusConnectorStatusUseCase:
    return GetNucleusConnectorStatusUseCase(get_nucleus_connector())
