from datetime import timedelta

import pytest

from subclean.cue import Cue
from subclean.formats import markup
from subclean.processors import PROCESSORS, SDH, Options, build, run, sdh
from tests.conftest import parse_line, texts


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("[camera shutter]", True),
        ("-[camera shutter]", True),
        ("-  [camera shutter]", True),
        ("(distant shouting))", True),
        ("[ distant shouting ]", True),
        ("♪", True),
        ("- ♪ ♪", True),
        ("♪ (SOFT PIANO MUSIC PLAYS)) ♪", True),
        ("(distant shouting,", False),
        ("weapons clashing))", False),
        ("-[journalists] Christine!", False),
        ("- TAMIKA: Yeah.", False),
    ],
)
def test_is_hi(line: str, expected: bool) -> None:
    assert sdh.is_hi(line) is expected


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("that's for you. [sighs]", "that's for you. "),
        ("‐TEACHER: blabla...", "‐blabla..."),
        ("[Laura] sentence", "sentence"),
        ("<i>[Laura]</i> <i>sentence</i>", "<i>sentence</i>"),
        ("- CHRISTOPHER:<i> Hello?</i>", "- <i>Hello?</i>"),
        ("9:17 a.m., to be specific,", "9:17 a.m., to be specific,"),
        ("between 4:00 and 6:00.", "between 4:00 and 6:00."),
        ("Elsa: Death is everywhere", "Death is everywhere"),
        ("Old Man: <i>...what?</i>", "Old Man: <i>...what?</i>"),
        ("JOHN: what?", "what?"),
        ("O'Brien #2: No.", "No."),
        ("Wait: stop.", "Wait: stop."),
        ("(sighs) Wait: stop.", "Wait: stop."),
        ("He said: No.", "He said: No."),
        ("Then it hit me:", "Then it hit me:"),
        (
            "I got some time between 4:00 and 6:00.",
            "I got some time between 4:00 and 6:00.",
        ),
    ],
)
def test_clean_hi(line: str, expected: str) -> None:
    assert markup.dump_line(sdh.clean_hi(parse_line(line))) == expected


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("that's for you. [sighs]", "that's for you. "),
        (
            "on my part, I mean, [laughs] utter idiocy.",
            "on my part, I mean,  utter idiocy.",
        ),
        (
            "telling a joke [laughs], I mean, [continues laughing] you should've seen him.",
            "telling a joke , I mean,  you should've seen him.",
        ),
    ],
)
def test_clean_parentheses(line: str, expected: str) -> None:
    assert sdh.clean_parentheses(parse_line(line)).text == expected


@pytest.mark.parametrize("line", ["♪", "- ♪ ♪"])
def test_is_simple_hi(line: str) -> None:
    assert sdh.is_simple_hi(line)


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("(distant shouting))", True),
        ("[ distant shouting ]", True),
        ("-[camera shutter]", True),
        ("(distant shouting,", False),
        ("weapons clashing))", False),
        ("[laughing nervously]:", False),
    ],
)
def test_is_parentheses(line: str, expected: bool) -> None:
    assert sdh.is_parentheses(line) is expected


@pytest.mark.parametrize(
    "line",
    [
        "♪ ominous music ♪",
        "- ♪ mysterious music ♪",
        " ♪ dramatic music ♪",
        "♪ upbeat music plays ♪",
        "♪ light orchestral music ♪",
        "♪ upbeat folk music playing ♪",
        "♪ swelling orchestral music plays ♪",
        "♪ upbeat song playing over speakers ♪",
        "♪ upbeat song playing over headphones ♪",
        "♪ soft, dramatic music ♪",
        "♪ music intensifies ♪",
        "♪ music swells ♪",
        "♪ dark music swells ♪",
        "♪ dramatic musical sting ♪",
        "♪ uneasy musical crescendo ♪",
        "♪ up‐tempo percussive music playing ♪",
        "quiet, eerie music ",
        "droning music fades in ",
        "women vocalizing eerily ",
        "suspenseful, percussive music",
    ],
)
def test_is_music(line: str) -> None:
    assert sdh.is_music(line)


def test_is_not_music() -> None:
    assert not sdh.is_music("this is not a music subtitle")


def test_sdh(load) -> None:
    cues = load("sub_sdh.srt")
    assert len(cues) == 4
    result = run(cues, [("SDH", SDH())])
    assert len(result) == 2
    assert texts(result[1]) == ["I got some time", "between 4:00 and 6:00."]


@pytest.mark.parametrize("template", ["{}", "- {}", "<i>{}</i>"])
@pytest.mark.parametrize("before", ["", "[sighs] ", "(sighs) ", "*sighs* ", "[a] (b) "])
@pytest.mark.parametrize("name", ["", "JOHN: ", "MAN #2 [on TV]: "])
@pytest.mark.parametrize("dialogue", ["No.", "What the f***", "It's 5:30 now."])
@pytest.mark.parametrize("after", ["", " [sobs]", " (sobs)", " *sobs*"])
def test_keeps_dialogue_between_labels(
    template: str, before: str, name: str, dialogue: str, after: str
) -> None:
    line = parse_line(template.format(before + name + dialogue + after))
    cue = Cue(timedelta(0), timedelta(1), (line,))
    (result,) = run([cue], build(PROCESSORS, Options()))
    assert markup.dump("", result.lines) == template.format(dialogue)
