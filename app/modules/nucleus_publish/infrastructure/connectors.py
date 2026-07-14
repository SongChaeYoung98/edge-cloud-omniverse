from pathlib import Path
import shutil

from app.modules.nucleus_publish.domain.models import PublishArtifact
from app.shared.config.settings import Settings
from app.shared.domain.errors import BusinessError


class MockNucleusConnector:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def publish(self, artifact: PublishArtifact) -> str:
        return f"{self.settings.nucleus_base_uri}{artifact.nucleus_target_path}"

    def diagnostics(self) -> dict:
        return {"mode": "mock", "available": True, "details": "Mock connector enabled"}


class FilesystemMirrorNucleusConnector:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def publish(self, artifact: PublishArtifact) -> str:
        source = Path(artifact.local_scene_path)
        if not source.exists():
            raise BusinessError("Local scene file does not exist")

        relative_target = artifact.nucleus_target_path.lstrip("/").replace("/", "\\")
        destination = Path(self.settings.nucleus_local_mirror_root) / relative_target
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
        return f"{self.settings.nucleus_base_uri}{artifact.nucleus_target_path}"

    def diagnostics(self) -> dict:
        return {
            "mode": "filesystem",
            "available": True,
            "details": f"Mirroring into {self.settings.nucleus_local_mirror_root}",
        }


class OmniClientNucleusConnector:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        try:
            import omni.client as omni_client
        except Exception as exc:  # pragma: no cover - environment dependent
            raise BusinessError("omni.client is not installed") from exc
        self.omni_client = omni_client

    async def publish(self, artifact: PublishArtifact) -> str:
        target_uri = f"{self.settings.nucleus_base_uri}{artifact.nucleus_target_path}"
        folder_uri = target_uri.rsplit("/", 1)[0]
        result = self.omni_client.create_folder(folder_uri)
        if getattr(result, "name", str(result)) not in {"OK", "ERROR_ALREADY_EXISTS"}:
            raise BusinessError(f"Failed to create Nucleus folder: {result}")

        source_url = self.omni_client.make_file_url(artifact.local_scene_path)
        copy_result = self.omni_client.copy(source_url, target_uri)
        if getattr(copy_result, "name", str(copy_result)) != "OK":
            raise BusinessError(f"Failed to publish to Nucleus: {copy_result}")
        return target_uri

    def diagnostics(self) -> dict:
        return {
            "mode": "omni_client",
            "available": True,
            "details": "omni.client import succeeded",
        }
