"""Port-level tests for the integration ports.

Verifies that the shared port protocols cover the storage/messaging
needs and that the ports module stays implementation-free: no concrete
backend library (OpenCV, PyTorch, ONNX Runtime, MinIO, Redis, ...) may be
imported by the consumer or required to satisfy the interfaces.
"""

from __future__ import annotations

import inspect
import re
import subprocess
import sys
from pathlib import Path

import pytest

import shared.ports as ports

pytestmark = pytest.mark.unit

# Root folder holding `shared`, so `python -c "import shared.ports"` works.
PROJECT_SRC = Path(__file__).resolve().parents[1]

# Concrete backend libraries that must never be imported by the ports module.
CONCRETE_BACKENDS = (
    "cv2",
    "opencv",
    "torch",
    "onnxruntime",
    "tensorrt",
    "tensorflow",
    "numpy",
    "minio",
    "redis",
    "paddle",
    "ultralytics",
    "pyzbar",
)

PORT_CLASSES = (
    "ComputeRuntimePort",
    "VisionPort",
    "StoragePort",
    "MessageBrokerPort",
    "LoggingPort",
    "TelemetryPort",
    "MetricsPort",
    "HealthCheckPort",
)


def test_all_integration_ports_are_exposed() -> None:
    for name in PORT_CLASSES:
        assert hasattr(ports, name), f"{name} is not defined in shared/ports.py"


def test_storage_port_covers_storage_needs() -> None:
    required = ("upload", "download", "delete", "get_presigned_url")
    for method in required:
        assert hasattr(ports.StoragePort, method), f"StoragePort is missing {method}"


def test_message_broker_port_covers_messaging_needs() -> None:
    required = ("publish", "subscribe", "disconnect")
    for method in required:
        assert hasattr(ports.MessageBrokerPort, method), (
            f"MessageBrokerPort is missing {method}"
        )


def test_ports_module_has_no_concrete_backend_imports() -> None:
    source = inspect.getsource(ports)
    for backend in CONCRETE_BACKENDS:
        pattern = re.compile(
            rf"^\s*(?:import\s+{backend}\b|from\s+{backend}\b)",
            re.MULTILINE,
        )
        assert not pattern.search(source), (
            f"shared/ports.py imports concrete backend '{backend}'"
        )


def test_ports_namespace_has_no_concrete_backend_references() -> None:
    namespace = vars(ports)
    for backend in CONCRETE_BACKENDS:
        assert backend not in namespace, (
            f"shared/ports.py leaks concrete backend reference '{backend}'"
        )


def test_importing_ports_does_not_load_concrete_backends() -> None:
    """The ports module stays implementation-free in a clean interpreter.

    This is checked in an isolated subprocess because the production venv
    legitimately hosts ``onnxruntime``/``numpy`` for the real compute runtime
    tests; a process-wide ``sys.modules`` assertion in the test runner would
    be polluted by integration and unit tests that exercise them.
    """
    probe = (
        "import sys; "
        "import shared.ports; "
        "backends = %r; "
        "imported = {name.partition('.')[0] for name in sys.modules}; "
        "print(sorted(imported & set(backends)))"
    ) % (CONCRETE_BACKENDS,)
    result = subprocess.run(
        [sys.executable, "-c", probe],
        cwd=str(PROJECT_SRC),
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == "[]", (
        f"importing shared.ports pulled in {result.stdout.strip()}"
    )
