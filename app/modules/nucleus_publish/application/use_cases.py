from app.modules.nucleus_publish.application.contracts import NucleusPublisher
from app.modules.nucleus_publish.domain.models import PublishArtifact
from app.modules.nucleus_publish.domain.models import PublishResult


class PublishToNucleusUseCase:
    def __init__(self, publisher: NucleusPublisher) -> None:
        self.publisher = publisher

    async def execute(self, local_scene_path: str, nucleus_target_path: str) -> PublishResult:
        artifact = PublishArtifact.create(
            local_scene_path=local_scene_path,
            nucleus_target_path=nucleus_target_path,
        )
        return await self.publisher.publish(artifact)
