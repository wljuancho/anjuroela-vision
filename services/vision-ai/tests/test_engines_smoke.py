"""Smoke test guarding the D1 repair: ``app.engines`` must import cleanly.

Fails fast if the engine contract layer regresses (e.g. a relative import
resolves to the wrong sibling package or a referenced symbol disappears).
Every known engine type and every contract subpackage is imported so the
whole ``app.engines`` namespace is exercised, not just the top-level module.
"""

from __future__ import annotations

import importlib

import pytest

from app.runtime.engine_registry import KNOWN_ENGINE_TYPES

pytestmark = pytest.mark.unit

CONTRACT_SUBPACKAGES = ("interfaces", "dto", "events", "exceptions")


def test_app_engines_package_imports_and_exposes_contracts() -> None:
    import app.engines as engines

    assert engines.__all__
    assert "IDetectionEngine" in engines.__all__


def test_every_known_engine_package_imports() -> None:
    for engine_type in sorted(KNOWN_ENGINE_TYPES):
        module = importlib.import_module(f"app.engines.{engine_type}")
        assert module is not None


def test_every_engine_contract_subpackage_imports() -> None:
    for engine_type in sorted(KNOWN_ENGINE_TYPES):
        for subpackage in CONTRACT_SUBPACKAGES:
            module = importlib.import_module(
                f"app.engines.{engine_type}.contracts.{subpackage}"
            )
            assert module is not None


def test_shared_kernel_symbols_are_exposed() -> None:
    from app.engines.shared import IController, IEngine, IRepository

    assert IEngine is not None
    assert IRepository is not None
    assert IController is not None


def test_detection_engine_contract_is_importable() -> None:
    from app.engines import DetectionInput, DetectionOutput, IDetectionEngine

    assert IDetectionEngine is not None
    assert DetectionInput is not None
    assert DetectionOutput is not None
