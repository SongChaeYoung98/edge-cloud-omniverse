from datetime import UTC, datetime, timedelta

from app.modules.omniverse.domain.models import QueryWindow
from app.shared.config.settings import Settings
from app.shared.domain.errors import BusinessError


class WindowPolicy:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    def resolve(self, from_: datetime | None, to: datetime | None) -> QueryWindow:
        resolved_to = to or datetime.now(UTC)
        resolved_from = from_ or resolved_to - timedelta(hours=self.settings.default_window_hours)
        if resolved_from > resolved_to:
            raise BusinessError("from must be before to")
        return QueryWindow(from_=resolved_from, to=resolved_to)
