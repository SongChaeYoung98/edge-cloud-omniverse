from app.modules.nucleus_publish.application.diagnostics import NucleusConnectorStatus


class GetNucleusConnectorStatusUseCase:
    def __init__(self, connector) -> None:
        self.connector = connector

    async def execute(self) -> NucleusConnectorStatus:
        try:
            diagnostics = self.connector.diagnostics()
            return NucleusConnectorStatus(**diagnostics)
        except Exception as exc:
            return NucleusConnectorStatus(
                mode="unknown",
                available=False,
                details=str(exc),
            )
