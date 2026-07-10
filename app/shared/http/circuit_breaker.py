from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from threading import Lock


@dataclass
class BreakerSnapshot:
    consecutive_failures: int = 0
    opened_until: datetime | None = None


class InMemoryCircuitBreaker:
    def __init__(self, failure_threshold: int, reset_seconds: int) -> None:
        self.failure_threshold = failure_threshold
        self.reset_seconds = reset_seconds
        self._snapshot = BreakerSnapshot()
        self._lock = Lock()

    def ensure_available(self) -> None:
        with self._lock:
            if self._snapshot.opened_until and datetime.now(UTC) < self._snapshot.opened_until:
                raise RuntimeError("Circuit breaker is open")
            if self._snapshot.opened_until and datetime.now(UTC) >= self._snapshot.opened_until:
                self._snapshot = BreakerSnapshot()

    def mark_success(self) -> None:
        with self._lock:
            self._snapshot = BreakerSnapshot()

    def mark_failure(self) -> None:
        with self._lock:
            failures = self._snapshot.consecutive_failures + 1
            opened_until = None
            if failures >= self.failure_threshold:
                opened_until = datetime.now(UTC) + timedelta(seconds=self.reset_seconds)
            self._snapshot = BreakerSnapshot(consecutive_failures=failures, opened_until=opened_until)

    def snapshot(self) -> BreakerSnapshot:
        with self._lock:
            return BreakerSnapshot(
                consecutive_failures=self._snapshot.consecutive_failures,
                opened_until=self._snapshot.opened_until,
            )
