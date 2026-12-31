import re
from collections.abc import Callable
from typing import ClassVar

from subclean.line import Line
from subclean.processors.base import LineProcessor

type LineFix = Callable[[Line], Line]


def substitution(pattern: str, replacement: str) -> LineFix:
    compiled = re.compile(pattern)
    return lambda line: line.sub(compiled, replacement)


clean_dashes = substitution(r"^[-‐]+\s*", "- ")

fix_spaces = substitution(r"\b([.?!]+)([A-Z][a-z])", r"\1 \2")
_collapse_whitespace = substitution(r"\s+", " ")
_remove_space_before_punctuation = substitution(
    r"(?<!^-)(?<!\.{3})\s+([.,!?]+)(?!\d)", r"\1"
)
_collapse_space_after_punctuation = substitution(r"([.,!?]+)\s{2,}(?!$)", r"\1 ")
fix_hyphen = substitution(r"'’", "'")
fix_ampersand = substitution(r"&amp;", "&")
fix_quote = substitution(r"&quot;", '"')
fix_music = substitution(r"^#\s", "♪ ")


def trim_whitespace(line: Line) -> Line:
    return _collapse_whitespace(line).strip()


def fix_space_punctuation(line: Line) -> Line:
    return _collapse_space_after_punctuation(_remove_space_before_punctuation(line))


class Fixes(LineProcessor):
    fixes: ClassVar[tuple[LineFix, ...]] = ()

    def process_line(self, line: Line, /) -> Line:
        for fix in self.fixes:
            line = fix(line)
        return line


class Dialog(Fixes):
    fixes = (clean_dashes,)


class Error(Fixes):
    fixes = (
        fix_hyphen,
        fix_spaces,
        fix_space_punctuation,
        trim_whitespace,
        fix_ampersand,
        fix_quote,
        fix_music,
    )
