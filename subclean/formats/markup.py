"""Style tags and override codes as used in SRT files."""

import re
from collections.abc import Iterable, Iterator
from itertools import groupby

from subclean.line import Line, Style, common_prefix

_TOKEN = re.compile(
    r"""
    (?P<br><br\s*/?>)
    |<(?P<close>/?)(?P<name>[bius]|font)(?P<attributes>\s[^<>]*)?>
    |(?P<position>\{\\an?\d+\})
    |(?P<override>\{\\[^{}]*\})
    """,
    re.VERBOSE | re.IGNORECASE,
)
_ATTRIBUTE = re.compile(r"""([\w-]+)\s*=\s*(?:"([^"]*)"|'([^'"]*)'|([^\s"'>]+))""")


def _name(tag: str) -> str:
    return tag.partition(" ")[0]


def _font(attributes: str) -> str:
    values = (
        f'{key.lower()}="{double or single or bare}"'
        for key, double, single, bare in _ATTRIBUTE.findall(attributes)
    )
    return " ".join(("font", *values))


def _open(style: Style, name: str, attributes: str) -> Style:
    if name == "font":
        return (*style, _font(attributes))
    return style if name in style else (*style, name)


def _close(style: Style, name: str) -> Style:
    for i in reversed(range(len(style))):
        if _name(style[i]) == name:
            return style[:i] + style[i + 1 :]
    return style


def _split(line: Line) -> Iterator[Line]:
    start = 0
    for row in line.text.split("\n"):
        yield line.slice(start, start + len(row))
        start += len(row) + 1


def parse(markup: str) -> tuple[str, tuple[Line, ...]]:
    """Split markup into override codes for the whole cue and styled lines."""
    codes: list[str] = []
    positioned = False
    parts: list[Line] = []
    style: Style = ()
    end = 0
    for match in _TOKEN.finditer(markup):
        parts.append(Line.of(markup[end : match.start()], style))
        end = match.end()
        if match["br"]:
            parts.append(Line.of("\n"))
        elif match["name"]:
            name = match["name"].lower()
            if match["close"]:
                style = _close(style, name)
            else:
                style = _open(style, name, match["attributes"] or "")
        elif match["position"]:
            if not positioned:
                codes.append(match["position"])
            positioned = True
        elif all(part.is_blank() for part in parts):
            codes.append(match["override"])
        else:
            parts.append(Line.of(match["override"], style))
    parts.append(Line.of(markup[end:], style))
    lines = _split(Line.concat(parts))
    return "".join(codes), tuple(line for line in lines if not line.is_blank())


def _runs(line: Line) -> Iterator[tuple[str, Style]]:
    """Group characters by style, giving whitespace the style shared by its neighbors."""
    groups = groupby(
        zip(line.text, line.styles, strict=True),
        key=lambda char: None if char[0].isspace() else char[1],
    )
    runs = [("".join(char for char, _ in chars), style) for style, chars in groups]
    for i, (text, style) in enumerate(runs):
        if style is None:
            before = runs[i - 1][1] if i > 0 else None
            after = runs[i + 1][1] if i + 1 < len(runs) else None
            before, after = before or (), after or ()
            style = before[: common_prefix(before, after)]
        yield text, style


def dump_line(line: Line) -> str:
    result: list[str] = []
    current: Style = ()
    for text, style in (*_runs(line), ("", ())):
        shared = common_prefix(current, style)
        result += (f"</{_name(tag)}>" for tag in reversed(current[shared:]))
        result += (f"<{tag}>" for tag in style[shared:])
        result.append(text)
        current = style
    return "".join(result)


def dump(codes: str, lines: Iterable[Line]) -> str:
    return codes + "\n".join(map(dump_line, lines))
