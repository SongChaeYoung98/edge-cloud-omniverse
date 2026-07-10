from pydantic import BaseModel


class TelemetryRule(BaseModel):
    attribute_name: str
    template: str


class TelemetryRuleSet(BaseModel):
    prim_path_template: str
    rules: list[TelemetryRule]
