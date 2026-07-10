from app.modules.nucleus_publish.application.contracts import NucleusPublisher
from app.modules.nucleus_publish.domain.policies import IncrementalVersionPolicy
from app.modules.nucleus_publish.domain.models import PublishArtifact
from app.modules.nucleus_publish.domain.models import PublishResult
from app.modules.nucleus_publish.infrastructure.repositories import SqlitePublishHistoryRepository
from app.shared.config.settings import Settings
from datetime import UTC, datetime


class ConfigurableNucleusPublisher(NucleusPublisher):
    def __init__(
        self,
        settings: Settings,
        history_repository: SqlitePublishHistoryRepository,
        version_policy: IncrementalVersionPolicy,
        connector,
    ) -> None:
        self.settings = settings
        self.history_repository = history_repository
        self.version_policy = version_policy
        self.connector = connector

    async def publish(self, artifact: PublishArtifact) -> PublishResult:
        existing_versions = await self.history_repository.count_versions(artifact.nucleus_target_path)
        version = self.version_policy.build_version_id(existing_versions)
        nucleus_uri = await self.connector.publish(artifact)
        result = PublishResult(
            version_id=version.version_id,
            nucleus_uri=nucleus_uri,
            published_at=datetime.now(UTC),
        )
        return await self.history_repository.append(artifact.nucleus_target_path, result)
