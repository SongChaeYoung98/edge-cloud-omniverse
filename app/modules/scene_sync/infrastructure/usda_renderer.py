from app.modules.omniverse.domain.models import OmniverseLocationNode
from app.modules.omniverse.domain.models import SceneSnapshot


class UsdaSceneRenderer:
    def render(self, scene_id: str, snapshot: SceneSnapshot) -> str:
        lines = [
            "#usda 1.0",
            "(",
            f'    upAxis = "{self._sanitize_string("Y")}"',
            ")",
            "",
            'def Xform "World"',
            "{",
            f'    custom string edgeCloudSceneId = "{self._sanitize_string(scene_id)}"',
            f'    custom string generatedAt = "{snapshot.generated_at.isoformat()}"',
        ]

        for location in snapshot.locations:
            lines.extend(self._render_location(location, indent=1))

        lines.append("}")
        lines.append("")
        return "\n".join(lines)

    def _render_location(self, node: OmniverseLocationNode, indent: int) -> list[str]:
        pad = "    " * indent
        prim_name = self._to_prim_name(node.location_code or node.location_name or f"Location_{node.location_id}")
        lines = [
            f'{pad}def Xform "{prim_name}"',
            f"{pad}{{",
            f'{pad}    custom string locationCode = "{self._sanitize_string(node.location_code)}"',
            f'{pad}    custom string locationName = "{self._sanitize_string(node.location_name)}"',
            f'{pad}    custom string locationType = "{self._sanitize_string(node.location_type)}"',
            f"{pad}    custom int locationId = {node.location_id}",
            f"{pad}    custom bool active = {'true' if node.active else 'false'}",
            f"{pad}    custom int openAlarmCount = {node.open_alarm_count}",
        ]

        if node.edge_device:
            lines.extend([
                f'{pad}    custom string edgeSerialNo = "{self._sanitize_string(node.edge_device.serial_no)}"',
                f'{pad}    custom string edgeStatus = "{self._sanitize_string(node.edge_device.device_status)}"',
            ])

        for child in node.children:
            lines.extend(self._render_location(child, indent + 1))

        lines.append(f"{pad}}}")
        return lines

    def _to_prim_name(self, value: str) -> str:
        filtered = "".join(char if char.isalnum() else "_" for char in value)
        filtered = filtered.strip("_") or "Node"
        if filtered[0].isdigit():
            filtered = f"Node_{filtered}"
        return filtered

    def _sanitize_string(self, value: str) -> str:
        return value.replace("\\", "\\\\").replace('"', '\\"')
