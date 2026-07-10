from functools import lru_cache

from app.modules.telemetry_projection.application.use_cases import ProjectTelemetryUseCase
from app.modules.telemetry_projection.infrastructure.rule_sets import build_default_rule_set
from app.modules.telemetry_projection.infrastructure.projectors import RuleBasedTelemetryProjector
from app.shared.config.settings import get_settings


@lru_cache
def get_telemetry_rule_based_projector() -> RuleBasedTelemetryProjector:
    return RuleBasedTelemetryProjector(rule_set=build_default_rule_set(get_settings()))


def get_project_telemetry_use_case() -> ProjectTelemetryUseCase:
    return ProjectTelemetryUseCase(projector=get_telemetry_rule_based_projector())
