"""Tests for the dependency injection container."""

from __future__ import annotations

from typing import Protocol

import pytest

from app.runtime.container import Container
from app.runtime.exceptions import CircularDependencyError, ContainerResolutionError

pytestmark = pytest.mark.unit


class ServiceProtocol(Protocol):
    def greet(self) -> str: ...


class LoggerProtocol(Protocol):
    def write(self, message: str) -> None: ...


class ServiceImpl:
    def __init__(self, logger: LoggerProtocol) -> None:
        self.logger = logger

    def greet(self) -> str:
        self.logger.write("hello")
        return "hi"


class LoggerImpl:
    def write(self, message: str) -> None:
        self._last = message


def test_register_and_resolve() -> None:
    container = Container()
    container.register(ServiceProtocol, lambda c: ServiceImpl(LoggerImpl()))
    service = container.resolve(ServiceProtocol)
    assert isinstance(service, ServiceImpl)


def test_factory_receives_the_container() -> None:
    container = Container()
    container.register(LoggerProtocol, lambda c: LoggerImpl())
    container.register(
        ServiceProtocol,
        lambda c: ServiceImpl(c.resolve(LoggerProtocol)),
    )
    service = container.resolve(ServiceProtocol)
    assert isinstance(service.logger, LoggerImpl)


def test_resolution_is_singleton() -> None:
    container = Container()
    container.register(ServiceProtocol, lambda c: ServiceImpl(LoggerImpl()))
    first = container.resolve(ServiceProtocol)
    second = container.resolve(ServiceProtocol)
    assert first is second


def test_register_replaces_previous_factory() -> None:
    container = Container()
    container.register(ServiceProtocol, lambda c: ServiceImpl(LoggerImpl()))
    first = container.resolve(ServiceProtocol)
    container.register(ServiceProtocol, lambda c: ServiceImpl(LoggerImpl()))
    second = container.resolve(ServiceProtocol)
    assert first is not second


def test_missing_binding_raises_typed_error() -> None:
    container = Container()
    with pytest.raises(ContainerResolutionError):
        container.resolve(ServiceProtocol)


def test_circular_dependency_raises_typed_error() -> None:
    container = Container()

    class A:
        def __init__(self, b: "B") -> None:
            self.b = b

    class B:
        def __init__(self, a: "A") -> None:
            self.a = a

    container.register(A, lambda c: A(c.resolve(B)))
    container.register(B, lambda c: B(c.resolve(A)))

    with pytest.raises(CircularDependencyError):
        container.resolve(A)
