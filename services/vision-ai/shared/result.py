from __future__ import annotations

from typing import Any, Callable, Generic, TypeVar

T = TypeVar("T")
E = TypeVar("E")
U = TypeVar("U")


class Ok(Generic[T]):
    """Represents a successful result containing a value."""

    __match_args__ = ("_value",)

    def __init__(self, value: T) -> None:
        self._value = value

    @property
    def value(self) -> T:
        return self._value

    def is_ok(self) -> bool:
        return True

    def is_error(self) -> bool:
        return False

    def unwrap(self) -> T:
        return self._value

    def map(self, fn: Callable[[T], U]) -> Result[U, Any]:
        return Ok(fn(self._value))

    def __repr__(self) -> str:
        return f"Ok({self._value!r})"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Ok):
            return self._value == other._value
        return NotImplemented


class Error(Generic[E]):
    """Represents a failed result containing an error."""

    __match_args__ = ("_error",)

    def __init__(self, error: E) -> None:
        self._error = error

    @property
    def error(self) -> E:
        return self._error

    def is_ok(self) -> bool:
        return False

    def is_error(self) -> bool:
        return True

    def unwrap(self) -> Any:
        raise self._error

    def map(self, fn: Callable[[Any], Any]) -> Error[E]:
        return Error(self._error)

    def __repr__(self) -> str:
        return f"Error({self._error!r})"

    def __eq__(self, other: Any) -> bool:
        if isinstance(other, Error):
            return self._error == other._error
        return NotImplemented


Result = Ok[T] | Error[E]
"""Result type alias.

Use Ok(value) for success and Error(err) for failure.
Domain operations that can fail should return Result instead of raising exceptions.
"""
