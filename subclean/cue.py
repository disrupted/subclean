from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from datetime import timedelta
from typing import Self

from subclean.line import Line


@dataclass(frozen=True, slots=True)
class Cue:
    start: timedelta
    end: timedelta
    lines: tuple[Line, ...] = ()
    codes: str = ""

    def with_lines(self, lines: Iterable[Line]) -> Self:
        return replace(self, lines=tuple(lines))

    def map_lines(self, fn: Callable[[Line], Line | None]) -> Self:
        return self.with_lines(
            mapped for line in self.lines if (mapped := fn(line)) is not None
        )

    @property
    def text(self) -> str:
        return "\n".join(line.text for line in self.lines)
