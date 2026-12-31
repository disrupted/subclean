from collections.abc import Iterator, Sequence
from dataclasses import dataclass

from subclean.cue import Cue
from subclean.line import Line
from subclean.processors.base import Processor


def split_dialog(lines: Sequence[Line]) -> list[list[Line]]:
    chunks: list[list[Line]] = []
    for i, line in enumerate(lines):
        if i == 0 or line.is_dialog():
            chunks.append([line])
        else:
            chunks[-1].append(line)
    return chunks


@dataclass(frozen=True, slots=True)
class LineLength(Processor):
    max_length: int = 50

    def merge(self, lines: Sequence[Line]) -> Iterator[Line]:
        for chunk in split_dialog(lines):
            merged = Line.join(" ", chunk)
            if len(chunk) > 1 and len(merged) < self.max_length:
                yield merged
            else:
                yield from chunk

    def __call__(self, cues: Sequence[Cue], /) -> list[Cue]:
        return [cue.with_lines(self.merge(cue.lines)) for cue in cues]
