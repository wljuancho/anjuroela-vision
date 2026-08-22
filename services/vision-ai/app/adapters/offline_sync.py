"""Offline result queue that never overwrites human decisions."""

from dataclasses import dataclass, field
from enum import Enum
from typing import Callable, Dict, List, Optional
from uuid import UUID, uuid4

from app.engines.shared.vision_dto import AIPrediction, SupervisorDecision


class OfflineSyncState(str, Enum):
    """Lifecycle of a local operation awaiting transport synchronization."""

    PENDING = "PENDING"
    SYNCING = "SYNCING"
    SYNCED = "SYNCED"
    FAILED = "FAILED"


@dataclass(frozen=True)
class OfflineResultEnvelope:
    """Provisional AI result and optional human decision for synchronization."""

    prediction_id: UUID
    prediction: AIPrediction
    supervisor_decision: Optional[SupervisorDecision] = None
    envelope_id: UUID = field(default_factory=uuid4)


class OfflineResultQueue:
    """Queue offline predictions for later transport synchronization."""

    def __init__(self) -> None:
        self._pending: List[OfflineResultEnvelope] = []
        self._states: Dict[UUID, OfflineSyncState] = {}
        self._attempts: Dict[UUID, int] = {}
        self._prediction_ids: set[UUID] = set()

    def enqueue(self, envelope: OfflineResultEnvelope) -> None:
        """Store a provisional result without changing its decision fields."""
        if envelope.prediction_id in self._prediction_ids:
            return
        self._pending.append(envelope)
        self._prediction_ids.add(envelope.prediction_id)
        self._states[envelope.envelope_id] = OfflineSyncState.PENDING
        self._attempts[envelope.envelope_id] = 0

    def pending(self) -> List[OfflineResultEnvelope]:
        """Return operations waiting for a first send or an explicit retry."""
        return [
            item for item in self._pending
            if self._states[item.envelope_id] is OfflineSyncState.PENDING
        ]

    def state_of(self, envelope_id: UUID) -> OfflineSyncState:
        return self._states[envelope_id]

    def attempt_count(self, envelope_id: UUID) -> int:
        return self._attempts[envelope_id]

    def retry(self, envelope_id: UUID) -> None:
        """Make a failed operation eligible for another explicit sync attempt."""
        if self._states[envelope_id] is OfflineSyncState.FAILED:
            self._states[envelope_id] = OfflineSyncState.PENDING

    async def synchronize(
        self,
        sender: Callable[[OfflineResultEnvelope], object],
    ) -> int:
        """Send pending envelopes; the sender owns persistence semantics."""
        sent = 0
        for envelope in list(self._pending):
            if self._states[envelope.envelope_id] is not OfflineSyncState.PENDING:
                continue
            self._states[envelope.envelope_id] = OfflineSyncState.SYNCING
            self._attempts[envelope.envelope_id] += 1
            try:
                result = sender(envelope)
                if hasattr(result, "__await__"):
                    await result
            except Exception:
                self._states[envelope.envelope_id] = OfflineSyncState.FAILED
                continue
            self._states[envelope.envelope_id] = OfflineSyncState.SYNCED
            self._pending.remove(envelope)
            sent += 1
        return sent
