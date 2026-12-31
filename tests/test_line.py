import re

import pytest

from subclean.formats import markup
from subclean.line import Line
from tests.conftest import parse_line


@pytest.mark.parametrize(
    ("line", "pattern", "replacement", "expected"),
    [
        ("<i>[Laura]</i> sentence", r"\[.*\]\s*", "", "sentence"),
        ("<i>[Laura] Hello</i>", r"\[.*\]\s*", "", "<i>Hello</i>"),
        ("a <i>b</i> c", r"b", "", "a  c"),
        ("<i>End.</i>Next", r"([.])([A-Z])", r"\1 \2", "<i>End.</i> Next"),
        ("End.<i>Next</i>", r"([.])([A-Z])", r"\1 \2", "End. <i>Next</i>"),
        ("<i>-</i>dialog", r"^-+\s*", "- ", "<i>-</i> dialog"),
        ("<i>a &amp; b</i>", r"&amp;", "&", "<i>a & b</i>"),
        ("<i>aba</i>b", r"b", "xy", "<i>axya</i>xy"),
        ("<i>abc</i>", r"$", "!", "<i>abc!</i>"),
        ("<i>abc</i>", r"^", "!", "<i>!abc</i>"),
        ("<i>abc</i>", r"(x)?b", r"\1", "<i>ac</i>"),
        ("<i>abc</i>", r"x", "y", "<i>abc</i>"),
    ],
)
def test_sub(line: str, pattern: str, replacement: str, expected: str) -> None:
    result = parse_line(line).sub(re.compile(pattern), replacement)
    assert markup.dump_line(result) == expected


@pytest.mark.parametrize(
    ("pattern", "replacement"),
    [(r"a", "b"), (r"a+", "a"), (r"(a)(b)", r"\2\1"), (r"x*", "-"), (r"b", "bb")],
)
def test_sub_matches_re(pattern: str, replacement: str) -> None:
    text = "aab abba xxa"
    result = parse_line(f"<i>{text}</i>").sub(re.compile(pattern), replacement)
    assert result.text == re.sub(pattern, replacement, text)


def test_sub_empty_line() -> None:
    assert Line().sub(re.compile("^"), "a") == Line.of("a")


@pytest.mark.parametrize("text", ["", " ", "\u00a0", " test", "test  ", " a b "])
def test_strip(text: str) -> None:
    assert Line.of(text, ("i",)).strip() == Line.of(text.strip(), ("i",))


def test_join() -> None:
    lines = [Line.of("a", ("i",)), Line.of("b"), Line.of("c")]
    assert Line.join(" ", lines) == Line("a b c", (("i",), (), (), (), ()))
    assert Line.join(" ", []) == Line()


def test_styles_must_match_text() -> None:
    with pytest.raises(ValueError, match="same length"):
        Line("ab", ((),))
