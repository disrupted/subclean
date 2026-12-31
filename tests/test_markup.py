import pytest

from subclean.formats import markup


def normalize(text: str) -> str:
    return markup.dump(*markup.parse(text))


@pytest.mark.parametrize(
    "text",
    [
        "plain",
        "- <i>It's working.</i>",
        "<i>a</i>\n<i>b</i>",
        '<i>Previously on <font color="#ffff00">"TV Show"</font>...</i>',
        '<font color="red">a <font size="50">b</font> c</font>',
        r"{\an8}top",
        r"{\an8}{\fad(1,2)}top",
        r"some {\i1}text{\i0}",
        "a < b > c",
        "<3 <unknown>text</unknown> <start> <i'm>",
        "{note}",
    ],
)
def test_unchanged(text: str) -> None:
    assert normalize(text) == text


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<I>a</I> <B>b</B>", "<i>a</i> <b>b</b>"),
        ("<FONT COLOR='Red' size=5>a</FONT>", '<font color="Red" size="5">a</font>'),
        ("<i>a\nb</i>", "<i>a</i>\n<i>b</i>"),
        ("<i>\na\n</i>\nb", "<i>a</i>\nb"),
        ("<i>a<br>b<BR/>c</i>", "<i>a</i>\n<i>b</i>\n<i>c</i>"),
        ("<i>a", "<i>a</i>"),
        ("a</i> b", "a b"),
        ("<b>a <i>b</b> c</i>", "<b>a <i>b</i></b> <i>c</i>"),
        ("<i>a</i> <i>b</i>", "<i>a b</i>"),
        ("<i>a </i>b", "<i>a</i> b"),
        ("a<i> </i>b", "a b"),
        ("<i>a <i>b</i>", "<i>a b</i>"),
        ("<i></i>\na", "a"),
        (r"<i>{\an8}a</i>", r"{\an8}<i>a</i>"),
        ("{\\an8}a\n{\\an8}b", "{\\an8}a\nb"),
    ],
)
def test_normalized(text: str, expected: str) -> None:
    assert normalize(text) == expected
    assert normalize(expected) == expected
