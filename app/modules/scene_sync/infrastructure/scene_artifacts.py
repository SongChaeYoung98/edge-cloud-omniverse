from pathlib import Path

from app.modules.omniverse.domain.models import SceneSnapshot
from app.modules.scene_sync.infrastructure.usda_renderer import UsdaSceneRenderer
from app.shared.config.settings import Settings


class LocalSceneArtifactWriter:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.renderer = UsdaSceneRenderer()

    async def write_scene_snapshot(self, scene_id: str, snapshot: SceneSnapshot) -> str:
        output_dir = Path(self.settings.app_db_path).resolve().parent / "scene-artifacts" / scene_id
        output_dir.mkdir(parents=True, exist_ok=True)
        output_path = output_dir / f"{scene_id}.usda"
        output_path.write_text(self.renderer.render(scene_id, snapshot), encoding="utf-8")
        return str(output_path)
