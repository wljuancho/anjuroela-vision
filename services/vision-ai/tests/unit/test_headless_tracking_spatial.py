"""Headless tracking and temporary spatial-memory integration tests."""

from datetime import datetime
from uuid import uuid4

import pytest

from app.engines.shared.dto import DetectedObject, FrameReference
from app.engines.spatial_memory import HeadlessSpatialMemoryEngine, ObjectPosition, SpatialMemoryInput
from app.engines.tracking import HeadlessTrackingEngine, TrackingInput

pytestmark = pytest.mark.unit


def detection(identity: str = "same-case") -> DetectedObject:
    return DetectedObject(
        class_name="PACA", bounding_box=[10, 20, 30, 40],
        attributes={"headless_identity": identity},
    )


@pytest.mark.asyncio
async def test_same_detection_across_multiple_frames_keeps_one_track_and_lifecycle() -> None:
    engine = HeadlessTrackingEngine(max_age=0)
    await engine.initialize({})
    await engine.start()
    outputs = [
        await engine.track(TrackingInput(frame=FrameReference(frame_number=frame), detections=[detection()]))
        for frame in range(1, 6)
    ]

    assert {item.tracked_objects[0].track_id for item in outputs}.__len__() == 1
    assert outputs[0].new_tracks == 1
    assert all(item.new_tracks == 0 for item in outputs[1:])
    track_id = outputs[-1].tracked_objects[0].track_id
    assert len(await engine.get_track_history(track_id)) == 5
    await engine.track(TrackingInput(detections=[]))
    assert await engine.get_active_tracks() == []
    await engine.stop()
    assert not engine.is_running


@pytest.mark.asyncio
async def test_spatial_memory_has_validation_lifecycle_and_preserves_observations() -> None:
    memory = HeadlessSpatialMemoryEngine()
    validation_id = await memory.begin_validation()
    frame_id = uuid4()
    track_id = uuid4()
    await memory.process_frame(
        SpatialMemoryInput(
            frame_reference={"frame_id": frame_id, "timestamp": datetime(2026, 1, 1)},
            objects=[ObjectPosition(object_id=track_id, position=[1, 2], zone_id="recepcion")],
        )
    )
    observation = memory.observations()[0]
    assert validation_id
    assert memory.validation_active
    assert (observation.track_id, observation.frame_id, observation.position, observation.zone_id) == (
        track_id, frame_id, [1, 2], "recepcion"
    )
    await memory.finish_validation()
    assert not memory.validation_active
    assert memory.observations() == []


@pytest.mark.asyncio
async def test_tracking_to_spatial_memory_keeps_the_same_track_over_five_frames() -> None:
    tracker = HeadlessTrackingEngine()
    memory = HeadlessSpatialMemoryEngine()
    await memory.begin_validation()
    track_ids = []
    for frame_number in range(1, 6):
        frame = FrameReference(frame_number=frame_number)
        tracked = await tracker.track(TrackingInput(frame=frame, detections=[detection()]))
        track_id = tracked.tracked_objects[0].track_id
        track_ids.append(track_id)
        await memory.process_frame(
            SpatialMemoryInput(
                frame_reference={"frame_id": frame.frame_id, "timestamp": frame.timestamp},
                objects=[ObjectPosition(object_id=track_id, position=[frame_number, 0], zone_id="zona-a")],
            )
        )
    assert len(set(track_ids)) == 1
    assert len(memory.observations()) == 5
