"""Unit tests for provisional offline result synchronization."""

import pytest
from uuid import uuid4

from app.adapters.offline_sync import OfflineResultEnvelope, OfflineResultQueue, OfflineSyncState
from app.engines.shared.vision_dto import AIPrediction, SupervisorDecision

pytestmark = pytest.mark.unit


@pytest.mark.asyncio
async def test_offline_sync_preserves_prediction_and_decision() -> None:
    prediction = AIPrediction()
    prediction_id = uuid4()
    decision = SupervisorDecision(prediction_id=prediction_id, actor_id="supervisor-1")
    envelope = OfflineResultEnvelope(
        prediction_id=prediction_id,
        prediction=prediction,
        supervisor_decision=decision,
    )
    queue = OfflineResultQueue()
    sent = []

    queue.enqueue(envelope)
    count = await queue.synchronize(lambda item: sent.append(item))

    assert count == 1
    assert sent[0].prediction is prediction
    assert sent[0].supervisor_decision is decision
    assert queue.pending() == []


@pytest.mark.asyncio
async def test_failed_operation_records_attempt_and_can_be_retried() -> None:
    envelope = OfflineResultEnvelope(prediction_id=uuid4(), prediction=AIPrediction())
    queue = OfflineResultQueue()
    queue.enqueue(envelope)

    assert await queue.synchronize(lambda _: (_ for _ in ()).throw(RuntimeError("offline"))) == 0
    assert queue.state_of(envelope.envelope_id) is OfflineSyncState.FAILED
    assert queue.attempt_count(envelope.envelope_id) == 1
    queue.retry(envelope.envelope_id)
    assert await queue.synchronize(lambda _: None) == 1
    assert queue.state_of(envelope.envelope_id) is OfflineSyncState.SYNCED
    assert queue.attempt_count(envelope.envelope_id) == 2


@pytest.mark.asyncio
async def test_same_prediction_is_enqueued_and_sent_only_once() -> None:
    prediction_id = uuid4()
    queue = OfflineResultQueue()
    queue.enqueue(OfflineResultEnvelope(prediction_id=prediction_id, prediction=AIPrediction()))
    queue.enqueue(OfflineResultEnvelope(prediction_id=prediction_id, prediction=AIPrediction()))
    sent = []
    assert await queue.synchronize(sent.append) == 1
    assert len(sent) == 1
