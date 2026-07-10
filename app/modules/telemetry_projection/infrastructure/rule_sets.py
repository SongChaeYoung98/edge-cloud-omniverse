from app.modules.telemetry_projection.domain.rules import TelemetryRule
from app.modules.telemetry_projection.domain.rules import TelemetryRuleSet
from app.shared.config.settings import Settings


def build_default_rule_set(settings: Settings) -> TelemetryRuleSet:
    return TelemetryRuleSet(
        prim_path_template=settings.telemetry_prim_path_template,
        rules=[
            TelemetryRule(
                attribute_name=settings.telemetry_state_attribute_name,
                template="{state_code}",
            ),
            TelemetryRule(
                attribute_name=settings.telemetry_quality_attribute_name,
                template=settings.telemetry_quality_format,
            ),
        ],
    )
