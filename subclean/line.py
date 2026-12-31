import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from itertools import takewhile
from typing import Self

type Style = tuple[str, ...]


def common_prefix(a: Sequence[str], b: Sequence[str]) -> int:
    """Number of leading items that are equal."""
    return sum(
        1 for _ in takewhile(lambda pair: pair[0] == pair[1], zip(a, b, strict=False))
    )


@dataclass(frozen=True, slots=True)
class Line:
    """Text with one style per character; a style is the tags around it, outermost first."""

    text: str = ""
    styles: tuple[Style, ...] = ()

    def __post_init__(self) -> None:
        if len(self.text) != len(self.styles):
            msg = "text and styles must have the same length"
            raise ValueError(msg)

    @classmethod
    def of(cls, text: str, style: Style = ()) -> Self:
        return cls(text, (style,) * len(text))

    @classmethod
    def concat(cls, parts: Sequence[Line]) -> Self:
        return cls(
            "".join(part.text for part in parts),
            tuple(style for part in parts for style in part.styles),
        )

    @classmethod
    def join(cls, separator: str, lines: Iterable[Line]) -> Self:
        parts = [part for line in lines for part in (cls.of(separator), line)]
        return cls.concat(parts[1:])

    def __len__(self) -> int:
        return len(self.text)

    def slice(self, start: int, end: int) -> Self:
        return type(self)(self.text[start:end], self.styles[start:end])

    def is_blank(self) -> bool:
        return not self.text.strip()

    def is_dialog(self) -> bool:
        return self.text.startswith("-")

    def strip(self) -> Self:
        start = len(self) - len(self.text.lstrip())
        return self.slice(start, len(self.text.rstrip()))

    def sub(self, pattern: re.Pattern[str], replacement: str) -> Self:
        """Like re.sub, but characters that stay the same keep their style."""
        parts: list[Line] = []
        position = 0
        for match in pattern.finditer(self.text):
            old, new = match.group(), match.expand(replacement)
            prefix = common_prefix(old, new)
            suffix = common_prefix(old[prefix:][::-1], new[prefix:][::-1])
            start, end = match.start() + prefix, match.end() - suffix
            inserted = new[prefix : len(new) - suffix]
            parts += (
                self.slice(position, start),
                Line.of(inserted, self._style_of_edit(start, end)),
            )
            position = end
        return self.concat([*parts, self.slice(position, len(self))])

    def _style_of_edit(self, start: int, end: int) -> Style:
        if not self.styles:
            return ()
        return self.styles[start if start < end else max(start - 1, 0)]
