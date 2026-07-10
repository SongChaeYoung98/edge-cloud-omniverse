from app.modules.telemetry_projection.application.contracts import TelemetryProjector
from app.modules.telemetry_projection.domain.models import TelemetryFrame
from app.modules.telemetry_projection.domain.models import TelemetryProjection
from app.modules.telemetry_projection.domain.rules import TelemetryRuleSet


class RuleBasedTelemetryProjector(TelemetryProjector):
    def __init__(self, rule_set: TelemetryRuleSet) -> None:
        self.rule_set = rule_set

    async def project(self, frame: TelemetryFrame) -> list[TelemetryProjection]:
        base_path = self.rule_set.prim_path_template.format(edge_id=frame.edge_id)
        payload = frame.model_dump(mode="json")
        return [
            TelemetryProjection(
                target_prim_path=base_path,
                attribute_name=rule.attribute_name,
                value=rule.template.format(**payload),
            )
            for rule in self.rule_set.rules
        ]
