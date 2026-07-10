from typing import Protocol

from app.modules.nucleus_publish.domain.models import PublishArtifact
from app.modules.nucleus_publish.domain.models import PublishResult


class NucleusPublisher(Protocol):
    async def publish(self, artifact: PublishArtifact) -> PublishResult: ...
