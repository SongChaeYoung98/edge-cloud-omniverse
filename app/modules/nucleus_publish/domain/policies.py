from pydantic import BaseModel


class VersionPolicyResult(BaseModel):
    version_id: str


class IncrementalVersionPolicy:
    def build_version_id(self, existing_versions: int) -> VersionPolicyResult:
        return VersionPolicyResult(version_id=f"v{existing_versions + 1:04d}")
