"""Temporary, in-memory spatial memory with explicit validation lifecycle."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Any, Dict, List, Optional
from uuid import UUID, uuid4

from app.engines.spatial_memory.contracts.dto import (
    ObjectPosition,
    SpatialMemoryInput,
    SpatialMemoryOutput,
)
from app.engines.spatial_memory.contracts.interfaces import ISpatialMemoryEngine


@dataclass(frozen=True)
class TemporalSpatialObservation:
    """A single track position retained only while a validation is active."""

    track_id: UUID
    frame_id: UUID
    position: List[float]
    zone_id: Optional[str]
    timestamp: datetime
    state: str


class HeadlessSpatialMemoryEngine(ISpatialMemoryEngine):
    """Store observations in memory; no mapping, persistence, or learning."""

    def __init__(self) -> None:
        self._initialized = False
        self._running = False
        self._validation_id: Optional[UUID] = None
        self._observations: List[TemporalSpatialObservation] = []
        self._zones: Dict[UUID, Dict[str, Any]] = {}

    async def initialize(self, config: Dict[str, Any]) -> None:
        self._initialized = True

    async def start(self) -> None:
        self._running = True

    async def process(self, input_data: SpatialMemoryInput) -> SpatialMemoryOutput:
        return await self.process_frame(input_data)

    async def stop(self) -> None:
        self._running = False

    async def reset(self) -> None:
        await self.finish_validation()

    async def configure(self, config: Dict[str, Any]) -> None:
        return None

    @property
    def is_initialized(self) -> bool:
        return self._initialized

    @property
    def is_running(self) -> bool:
        return self._running

    @property
    def engine_id(self) -> str:
        return "headless-spatial-memory-1"

    @property
    def engine_type(self) -> str:
        return "spatial_memory"

    async def begin_validation(self, validation_id: Optional[UUID] = None) -> UUID:
        """Start a fresh temporary memory scope for one validation."""
        self._validation_id = validation_id or uuid4()
        self._observations.clear()
        return self._validation_id

    async def finish_validation(self) -> None:
        """End the validation and clear all temporary observations."""
        self._validation_id = None
        self._observations.clear()

    @property
    def validation_active(self) -> bool:
        return self._validation_id is not None

    def observations(self) -> List[TemporalSpatialObservation]:
        return list(self._observations)

    async def process_frame(self, input_data: SpatialMemoryInput) -> SpatialMemoryOutput:
        if not self.validation_active:
            raise RuntimeError("A validation must be active before storing spatial observations")
        frame = input_data.frame_reference or {}
        frame_id = frame.get("frame_id", uuid4())
        timestamp = frame.get("timestamp", input_data.timestamp)
        for object_position in input_data.objects:
            self._observations.append(
                TemporalSpatialObservation(
                    track_id=object_position.object_id,
                    frame_id=frame_id,
                    position=list(object_position.position),
                    zone_id=object_position.zone_id,
                    timestamp=timestamp,
                    state=object_position.state,
                )
            )
        return SpatialMemoryOutput(
            request_id=input_data.request_id,
            object_zones={
                item.object_id: [] for item in input_data.objects
            },
        )

    async def add_zone(self, zone: Dict[str, Any]) -> UUID:
        zone_id = zone.get("zone_id", uuid4())
        self._zones[zone_id] = dict(zone)
        return zone_id

    async def remove_zone(self, zone_id: UUID) -> None:
        self._zones.pop(zone_id, None)

    async def get_zone_occupancy(self, zone_id: UUID) -> List[Dict[str, Any]]:
        zone = self._zones.get(zone_id, {})
        name = zone.get("name")
        return [
            {"object_id": item.track_id, "position": item.position}
            for item in self._observations
            if item.zone_id == name
        ]

    async def get_object_zones(self, object_id: UUID) -> List[UUID]:
        return [
            zone_id for zone_id, zone in self._zones.items()
            if any(item.track_id == object_id and item.zone_id == zone.get("name") for item in self._observations)
        ]

    async def get_spatial_relationships(self, object_id: UUID) -> Dict[str, Any]:
        return {}

    async def clear_memory(self) -> None:
        self._observations.clear()
