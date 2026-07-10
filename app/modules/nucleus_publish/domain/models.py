from datetime import UTC, datetime

from pydantic import BaseModel


class PublishArtifact(BaseModel):
    local_scene_path: str
    nucleus_target_path: str
    requested_at: datetime

    @classmethod
    def create(cls, local_scene_path: str, nucleus_target_path: str) -> "PublishArtifact":
        return cls(
            local_scene_path=local_scene_path,
            nucleus_target_path=nucleus_target_path,
            requested_at=datetime.now(UTC),
        )


class PublishResult(BaseModel):
    version_id: str
    nucleus_uri: str
    published_at: datetime
