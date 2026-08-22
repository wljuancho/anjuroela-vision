"""Unit tests for model-independent visual counting rules."""

from uuid import uuid4

import pytest

from app.engines.shared.counting_policy import compose_visual_counts
from app.engines.shared.vision_dto import PhysicalObjectType, VisualObservation

pytestmark = pytest.mark.unit


def test_complete_pack_suppresses_contained_units() -> None:
    unit_a = VisualObservation(physical_type=PhysicalObjectType.UNIDAD)
    unit_b = VisualObservation(physical_type=PhysicalObjectType.UNIDAD)
    pack = VisualObservation(
        physical_type=PhysicalObjectType.PACA,
        contained_entity_ids=[unit_a.entity_id, unit_b.entity_id],
    )

    result = compose_visual_counts([unit_a, unit_b, pack])

    assert [(item.physical_type, item.quantity) for item in result.counts] == [
        (PhysicalObjectType.PACA, 1)
    ]
    assert set(result.counts[0].suppressed_entity_ids) == {
        unit_a.entity_id,
        unit_b.entity_id,
    }


def test_loose_unit_is_counted_independently() -> None:
    result = compose_visual_counts(
        [VisualObservation(physical_type=PhysicalObjectType.UNIDAD)]
    )

    assert result.counts[0].physical_type is PhysicalObjectType.UNIDAD
    assert result.counts[0].quantity == 1


def test_incomplete_pack_remains_a_distinct_visual_type() -> None:
    result = compose_visual_counts(
        [VisualObservation(physical_type=PhysicalObjectType.PACA_INCOMPLETA)]
    )

    assert result.counts[0].physical_type is PhysicalObjectType.PACA_INCOMPLETA
    assert result.counts[0].quantity == 1


def test_repeated_observation_entity_is_counted_once() -> None:
    entity_id = uuid4()
    first = VisualObservation(
        entity_id=entity_id,
        physical_type=PhysicalObjectType.PACA,
        frame_numbers=[1],
    )
    repeated = VisualObservation(
        entity_id=entity_id,
        physical_type=PhysicalObjectType.PACA,
        frame_numbers=[2],
    )

    result = compose_visual_counts([first, repeated])

    assert result.counts[0].quantity == 1
    assert result.duplicate_entity_ids == [entity_id]


def test_multiple_frame_entities_with_same_track_are_counted_once() -> None:
    track_id = uuid4()
    result = compose_visual_counts([
        VisualObservation(physical_type=PhysicalObjectType.PACA, track_id=track_id),
        VisualObservation(physical_type=PhysicalObjectType.PACA, track_id=track_id),
    ])

    assert result.counts[0].quantity == 1
    assert result.duplicate_track_ids == [track_id]
