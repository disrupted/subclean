from pathlib import Path

import pytest

from subclean import io
from subclean.cue import Cue
from subclean.formats import markup
from subclean.line import Line

RESOURCES = Path(__file__).parent / "resources"


def parse_line(text: str) -> Line:
    _, lines = markup.parse(text)
    return lines[0] if lines else Line()


def texts(cue: Cue) -> list[str]:
    return [line.text for line in cue.lines]


@pytest.fixture
def load():
    def _load(name: str) -> list[Cue]:
        return io.load(RESOURCES / name)

    return _load
