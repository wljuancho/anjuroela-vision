from __future__ import annotations

from dataclasses import dataclass
from typing import Generic, Protocol, TypeVar, runtime_checkable

from app.core.domain.entities.detection import Detection
from app.core.domain.entities.frame import Frame
from app.core.domain.entities.session import Session

T = TypeVar("T")


class Specification(Protocol, Generic[T]):
    """Base specification protocol for composable predicates.

    Specifications encapsulate business rules as testable predicates.
    They can be composed with & (AND), | (OR), and ~ (NOT) operators.
    """

    def is_satisfied_by(self, candidate: T) -> bool:
        """Return True if the candidate satisfies this specification."""
        ...

    def __and__(self, other: Specification[T]) -> AndSpecification[T]:
        """Combine two specifications with AND logic."""
        return AndSpecification(left=self, right=other)

    def __or__(self, other: Specification[T]) -> OrSpecification[T]:
        """Combine two specifications with OR logic."""
        return OrSpecification(left=self, right=other)

    def __invert__(self) -> NotSpecification[T]:
        """Negate this specification with NOT logic."""
        return NotSpecification(spec=self)


@dataclass(frozen=True)
class AndSpecification(Generic[T]):
    """Composite specification requiring both to be satisfied."""

    left: Specification[T]
    right: Specification[T]

    def is_satisfied_by(self, candidate: T) -> bool:
        return self.left.is_satisfied_by(candidate) and self.right.is_satisfied_by(candidate)


@dataclass(frozen=True)
class OrSpecification(Generic[T]):
    """Composite specification requiring at least one to be satisfied."""

    left: Specification[T]
    right: Specification[T]

    def is_satisfied_by(self, candidate: T) -> bool:
        return self.left.is_satisfied_by(candidate) or self.right.is_satisfied_by(candidate)


@dataclass(frozen=True)
class NotSpecification(Generic[T]):
    """Composite specification negating the inner specification."""

    spec: Specification[T]

    def is_satisfied_by(self, candidate: T) -> bool:
        return not self.spec.is_satisfied_by(candidate)


# Concrete specification protocols for the vision domain


@runtime_checkable
class DetectionSpecification(Specification[Detection], Protocol):
    """Specification for filtering Detection entities."""
    ...


@runtime_checkable
class FrameSpecification(Specification[Frame], Protocol):
    """Specification for filtering Frame entities."""
    ...


@runtime_checkable
class SessionSpecification(Specification[Session], Protocol):
    """Specification for filtering Session entities."""
    ...
