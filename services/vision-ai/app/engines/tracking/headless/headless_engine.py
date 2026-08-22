"""Deterministic tracking for contractual tests, without visual association."""

from __future__ import annotations

from typing import Any, Dict, List
from uuid import UUID, uuid4

from app.engines.shared.dto import DetectedObject
from app.engines.tracking import ITrackingEngine, TrackingInput, TrackingOutput
from app.engines.tracking.contracts.dto.tracking_dto import TrackedObject


class HeadlessTrackingEngine(ITrackingEngine):
    """Maintain IDs only when an observation provides the same explicit key.

    The key is ``detection.attributes['headless_identity']``; when omitted,
    the detection ID is used.  This intentionally performs no visual, IoU, or
    embedding-based association.
    """

    def __init__(self, max_age: int = 30) -> None:
        self._initialized = False
        self._running = False
        self._max_age = max_age
        self._min_hits = 1
        self._tracks: Dict[str, TrackedObject] = {}

    async def initialize(self, config: Dict[str, Any]) -> None:
        self._initialized = True
        await self.configure(config)

    async def start(self) -> None:
        self._running = True

    async def process(self, input_data: TrackingInput) -> TrackingOutput:
        return await self.track(input_data)

    async def stop(self) -> None:
        self._running = False

    async def reset(self) -> None:
        self._tracks.clear()

    async def configure(self, config: Dict[str, Any]) -> None:
        if "max_age" in config:
            await self.set_max_age(int(config["max_age"]))
        if "min_hits" in config:
            await self.set_min_hits(int(config["min_hits"]))

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return "headless-tracker-1"

    @property
    def engine_type(self) -> str:
        return "tracking"

    async def track(self, input_data: TrackingInput) -> TrackingOutput:
        seen: set[str] = set()
        tracked: List[TrackedObject] = []
        new_tracks = 0
        for detection in input_data.detections:
            key = self._identity_for(detection)
            seen.add(key)
            previous = self._tracks.get(key)
            if previous is None:
                current = TrackedObject(
                    track_id=uuid4(), object=detection, age=1, hits=1,
                    trajectory=[self._point(detection)],
                )
                new_tracks += 1
            else:
                current = TrackedObject(
                    track_id=previous.track_id,
                    object=detection,
                    age=previous.age + 1,
                    hits=previous.hits + 1,
                    trajectory=[*previous.trajectory, self._point(detection)],
                )
            self._tracks[key] = current
            tracked.append(current)

        lost_tracks = 0
        for key, old in list(self._tracks.items()):
            if key in seen:
                continue
            aged = TrackedObject(
                track_id=old.track_id, object=old.object, age=old.age + 1,
                hits=old.hits, time_since_update=old.time_since_update + 1,
                trajectory=old.trajectory,
            )
            if aged.time_since_update > self._max_age:
                del self._tracks[key]
                lost_tracks += 1
            else:
                self._tracks[key] = aged
        return TrackingOutput(
            request_id=input_data.request_id,
            tracked_objects=tracked,
            new_tracks=new_tracks,
            lost_tracks=lost_tracks,
            frame_reference=input_data.frame,
        )

    async def initialize_tracks(self, detections: List[dict]) -> List[UUID]:
        output = await self.track(TrackingInput(detections=[DetectedObject(**item) for item in detections]))
        return [item.track_id for item in output.tracked_objects]

    async def get_track_history(self, track_id: UUID) -> List[dict]:
        for track in self._tracks.values():
            if track.track_id == track_id:
                return list(track.trajectory)
        return []

    async def delete_track(self, track_id: UUID) -> None:
        for key, track in list(self._tracks.items()):
            if track.track_id == track_id:
                del self._tracks[key]
                return

    async def get_active_tracks(self) -> List[UUID]:
        return [track.track_id for track in self._tracks.values()]

    async def set_max_age(self, max_age_frames: int) -> None:
        if max_age_frames < 0:
            raise ValueError("max_age_frames must be non-negative")
        self._max_age = max_age_frames

    async def set_min_hits(self, min_hits: int) -> None:
        if min_hits < 1:
            raise ValueError("min_hits must be at least one")
        self._min_hits = min_hits

    @staticmethod
    def _identity_for(detection: DetectedObject) -> str:
        return str(detection.attributes.get("headless_identity", detection.object_id))

    @staticmethod
    def _point(detection: DetectedObject) -> Dict[str, float]:
        x, y = (detection.bounding_box + [0.0, 0.0])[:2]
        return {"x": x, "y": y}
