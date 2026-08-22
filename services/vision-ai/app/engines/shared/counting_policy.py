"""Pure visual counting rules for temporal observations."""

from collections import defaultdict
from typing import Dict, Iterable, List, Set, Tuple
from uuid import UUID

from .vision_dto import PhysicalObjectType, VisualCount, VisualCountResult, VisualObservation


def compose_visual_counts(
    observations: Iterable[VisualObservation],
) -> VisualCountResult:
    """Count physical entities once and suppress units contained in packs."""
    observed = list(observations)
    unique_observations: Dict[UUID, VisualObservation] = {}
    duplicate_ids: Set[UUID] = set()
    duplicate_track_ids: Set[UUID] = set()
    for observation in observed:
        identity = observation.track_id or observation.entity_id
        if identity in unique_observations:
            duplicate_ids.add(observation.entity_id)
            if observation.track_id is not None:
                duplicate_track_ids.add(observation.track_id)
        unique_observations.setdefault(identity, observation)

    contained_ids: Set[UUID] = {
        entity_id
        for observation in unique_observations.values()
        if observation.physical_type is PhysicalObjectType.PACA
        for entity_id in observation.contained_entity_ids
    }
    groups: Dict[Tuple[PhysicalObjectType, str], List[UUID]] = defaultdict(list)
    suppressed_by_group: Dict[Tuple[PhysicalObjectType, str], List[UUID]] = defaultdict(list)
    for observation in unique_observations.values():
        if observation.entity_id in contained_ids:
            for parent in unique_observations.values():
                if observation.entity_id in parent.contained_entity_ids:
                    parent_key = (parent.physical_type, parent.reference_id or "")
                    suppressed_by_group[parent_key].append(observation.entity_id)
            continue
        key = (observation.physical_type, observation.reference_id or "")
        groups[key].append(observation.entity_id)

    counts = [
        VisualCount(
            physical_type=physical_type,
            quantity=len(entity_ids),
            reference_id=reference_id or None,
            source_entity_ids=entity_ids,
            suppressed_entity_ids=sorted(suppressed_by_group[(physical_type, reference_id)], key=str),
        )
        for (physical_type, reference_id), entity_ids in sorted(
            groups.items(), key=lambda item: (item[0][0].value, item[0][1])
        )
    ]
    return VisualCountResult(
        counts=counts,
        duplicate_entity_ids=sorted(duplicate_ids, key=str),
        duplicate_track_ids=sorted(duplicate_track_ids, key=str),
    )
