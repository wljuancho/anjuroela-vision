"""In-process LoggingPort, TelemetryPort, and MetricsPort adapters."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from shared.ports import SpanHandle


@dataclass(frozen=True)
class LogRecord:
    """A single structured log record captured by the in-process adapter."""

    level: str
    message: str
    fields: dict[str, Any] = field(default_factory=dict)


class InMemoryLoggingAdapter:
    """An in-process implementation of the LoggingPort protocol."""

    def __init__(self) -> None:
        self._records: list[LogRecord] = []

    @property
    def records(self) -> list[LogRecord]:
        """All captured log records, in order."""
        return list(self._records)

    def for_level(self, level: str) -> list[LogRecord]:
        """Records matching the given level."""
        return [record for record in self._records if record.level == level]

    async def log(
        self,
        level: str,
        message: str,
        fields: dict[str, Any] | None = None,
    ) -> None:
        """Capture a structured log record."""
        self._records.append(LogRecord(level=level, message=message, fields=dict(fields or {})))


class InMemorySpanHandle:
    """A span handle for the in-process telemetry adapter."""

    def __init__(self, span_id: str, name: str, attributes: dict[str, Any] | None = None) -> None:
        self.span_id = span_id
        self.name = name
        self.attributes: dict[str, Any] = dict(attributes or {})
        self.finished: bool = False

    def set_attribute(self, key: str, value: Any) -> None:
        """Set an attribute on the span."""
        self.attributes[key] = value

    def finish(self) -> None:
        """Finish the span."""
        self.finished = True


class InMemoryTelemetry:
    """An in-process implementation of the TelemetryPort protocol."""

    def __init__(self) -> None:
        self._spans: list[InMemorySpanHandle] = []

    @property
    def spans(self) -> list[InMemorySpanHandle]:
        """All started spans, in start order."""
        return list(self._spans)

    def start_span(self, name: str, attributes: dict[str, Any] | None = None) -> SpanHandle:
        """Start and record a new span."""
        handle = InMemorySpanHandle(
            span_id=f"span-{len(self._spans) + 1}",
            name=name,
            attributes=attributes,
        )
        self._spans.append(handle)
        return handle


class InMemoryMetrics:
    """An in-process implementation of the MetricsPort protocol."""

    def __init__(self) -> None:
        self._values: dict[str, list[float]] = {}

    def values(self, name: str) -> list[float]:
        """All recorded values for a metric name, in order."""
        return list(self._values.get(name, []))

    def total(self, name: str) -> float:
        """Sum of all recorded values for a metric name."""
        return sum(self._values.get(name, []))

    def record(
        self,
        name: str,
        value: float,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Record a metric value."""
        self._values.setdefault(name, []).append(float(value))

    def increment(
        self,
        name: str,
        amount: float = 1.0,
        labels: dict[str, str] | None = None,
    ) -> None:
        """Record an increment for a counter metric."""
        self._values.setdefault(name, []).append(float(amount))
