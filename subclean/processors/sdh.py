import re
from dataclasses import dataclass

from subclean.line import Line
from subclean.processors.base import LineProcessor

_SIMPLE_CHARS = re.compile(r"^[^a-z.,;?!]*$")
_SIMPLE_MARKERS = re.compile(r"[A-Z]{2,}|♪+")
_PARENTHESES_ONLY = re.compile(r"^[-‐\s]*([(\[][^)\]]+[)\]*]+|\*+[^*]+\*+)$")
_MUSIC = re.compile(
    r"""
    ^[-\ ♪]*\s?
    ([-‐a-z,]+\s)*
    \b(music(al)?|song|track)\b\s?
    (((play|swell)(s|ing)|intensifies|crescendo|sting)|(fades\ (in|out)))?\b
    (\s?over\s(headphones|speakers))?
    [\s♪]*$
    |vocalizing
    """,
    re.VERBOSE,
)
_NAME_END = r"(?!\.)(\s?[\[(][\w\s]*[\])])?:(?!\w)"
_CAPS_NAME = rf"(\b[-A-Z.']+\s?#?\d?){{1,2}}{_NAME_END}"
_TITLE_NAME = rf"(\b[A-Z][-A-Za-z.']*\s?#?\d?){{1,2}}{_NAME_END}(?!\W*[a-zß-ÿ])"
_NAME = rf"({_CAPS_NAME}|{_TITLE_NAME})\s*"
_LABEL = r"(\[([^\[\]]|\[[^\[\]]*\])*\]|\([^()]*\)|\*[^*]+\*(?![\w*])):*\s*"
_SPEAKER = re.compile(rf"^([-‐\s]+)?(({_LABEL})+({_NAME})?|{_NAME})")
_PARENTHESES = re.compile(r"[(\[].*?[)\]:]+|(?<![\w*])\*[^*]+\*:?(?![\w*])")
_BRACKETS = re.compile(r"[()\[\]]")


def is_simple_hi(line: str) -> bool:
    return bool(_SIMPLE_CHARS.search(line) and _SIMPLE_MARKERS.search(line))


def is_parentheses(line: str) -> bool:
    return _PARENTHESES_ONLY.search(line) is not None


def is_music(line: str) -> bool:
    return _MUSIC.search(line) is not None


def is_hi(line: str) -> bool:
    return is_simple_hi(line) or is_parentheses(line) or is_music(line)


def has_unbalanced_brackets(line: str) -> bool:
    return bool(_BRACKETS.search(line)) and (
        line.count("(") != line.count(")") or line.count("[") != line.count("]")
    )


def clean_parentheses(line: Line) -> Line:
    return line.sub(_PARENTHESES, "")


def clean_hi(line: Line) -> Line:
    return clean_parentheses(line.sub(_SPEAKER, r"\1"))


@dataclass(frozen=True, slots=True)
class SDH(LineProcessor):
    patterns: tuple[re.Pattern[str], ...] = ()

    def process_line(self, line: Line, /) -> Line | None:
        if is_hi(line.text) or has_unbalanced_brackets(line.text):
            return None
        cleaned = clean_hi(line)
        for pattern in self.patterns:
            cleaned = cleaned.sub(pattern, "")
        if cleaned != line and cleaned.text.strip() in {"-", "‐"}:
            return None
        return cleaned
