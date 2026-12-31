import pytest

from subclean.processors import LineLength
from subclean.processors.line_length import split_dialog
from tests.conftest import parse_line, texts


@pytest.mark.parametrize(
    ("lines", "expected"),
    [
        (["<i>- hi</i>", "<i>- bye</i>"], [["<i>- hi</i>"], ["<i>- bye</i>"]]),
        (["hello", "there"], [["hello", "there"]]),
        (["- hello", "there"], [["- hello", "there"]]),
        (["hello", "- there"], [["hello"], ["- there"]]),
        (["hello", "- there", "man"], [["hello"], ["- there", "man"]]),
        (["- hi", "- bye"], [["- hi"], ["- bye"]]),
        (["- hi", "bob", "- bye", "bob"], [["- hi", "bob"], ["- bye", "bob"]]),
        (["hi", "-bob", "- bye", "bob"], [["hi"], ["-bob"], ["- bye", "bob"]]),
        (
            ["-I'm gonna call the police,", "this can't keep happening."],
            [["-I'm gonna call the police,", "this can't keep happening."]],
        ),
        ([], []),
    ],
)
def test_split_dialog(lines: list[str], expected: list[list[str]]) -> None:
    chunks = split_dialog([parse_line(line) for line in lines])
    assert chunks == [[parse_line(line) for line in chunk] for chunk in expected]


def test_merge_short_lines(load) -> None:
    cues = load("sub_linelength.srt")
    assert [texts(cue) for cue in LineLength()(cues)] == [
        ["Go on now. What you got?"],
        texts(cues[1]),
        ["All right, let's pick up the pace."],
        ["- What if she's supposed to be with me?"],
        texts(cues[4]),
    ]


def test_max_length(load) -> None:
    cues = load("sub_linelength.srt")
    assert LineLength(max_length=10)(cues) == cues
