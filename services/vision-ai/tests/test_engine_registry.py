"""Tests for the engine registry."""

from __future__ import annotations

import pytest

from app.runtime.engine_registry import EngineRegistry, KNOWN_ENGINE_TYPES
from app.runtime.exceptions import EngineNotFoundError, EngineRegistrationError

pytestmark = pytest.mark.unit


class FakeEngine:
    def __init__(self, engine_id: str) -> None:
        self.engine_id = engine_id


def test_register_and_resolve_by_type() -> None:
    registry = EngineRegistry()
    engine = FakeEngine("det-1")
    registry.register("detection", "det-1", engine)
    assert registry.resolve("detection") is engine


def test_resolve_returns_primary_instance_for_type() -> None:
    registry = EngineRegistry()
    primary = FakeEngine("det-1")
    secondary = FakeEngine("det-2")
    registry.register("detection", "det-1", primary)
    registry.register("detection", "det-2", secondary)
    assert registry.resolve("detection") is primary


def test_resolve_by_id() -> None:
    registry = EngineRegistry()
    engine = FakeEngine("det-1")
    registry.register("detection", "det-1", engine)
    assert registry.resolve_by_id("det-1") is engine


def test_duplicate_id_raises_conflict_error() -> None:
    registry = EngineRegistry()
    registry.register("detection", "det-1", FakeEngine("det-1"))
    with pytest.raises(EngineRegistrationError):
        registry.register("tracking", "det-1", FakeEngine("det-1"))


def test_unknown_type_raises_typed_error() -> None:
    registry = EngineRegistry()
    with pytest.raises(EngineRegistrationError):
        registry.register("hologram", "holo-1", FakeEngine("holo-1"))


def test_known_engine_types_match_contract_set() -> None:
    assert "detection" in KNOWN_ENGINE_TYPES
    assert "tracking" in KNOWN_ENGINE_TYPES
    assert "inference" in KNOWN_ENGINE_TYPES


def test_resolve_unknown_type_raises_not_found() -> None:
    registry = EngineRegistry()
    with pytest.raises(EngineNotFoundError):
        registry.resolve("detection")


def test_resolve_by_unknown_id_raises_not_found() -> None:
    registry = EngineRegistry()
    with pytest.raises(EngineNotFoundError):
        registry.resolve_by_id("ghost-1")


def test_entries_for_returns_all_of_a_type() -> None:
    registry = EngineRegistry()
    registry.register("detection", "det-1", FakeEngine("det-1"))
    registry.register("detection", "det-2", FakeEngine("det-2"))
    assert {entry.engine_id for entry in registry.entries_for("detection")} == {
        "det-1",
        "det-2",
    }
    assert registry.entries_for("tracking") == []
