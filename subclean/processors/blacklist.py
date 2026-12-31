import re
from dataclasses import dataclass

from subclean.line import Line
from subclean.processors.base import LineProcessor

PATTERNS: tuple[str, ...] = (
    r"^[-_–*:.]+$",
    r"Addic7ed|Subscene|Podnapisi|OpenSubtitles|osdb\.link",
    r"Support us and become VIP member|remove all ads|Advertise your product or brand here|Hier könnte deine Werbung stehen",
    r"\b(rate this subtitle|Help other users to choose the best subtitles|Helfe anderen Usern die besten Untertitel auszuwählen)\b",
    r"^\W*(Übersetzung|Untertitel):",
    r"^\W*(sub(title)?s|subtitled|captions|captioned|(re-?)?sync(ed|hronized)?)(\W+(and|sub(title)?s|sync(ed)?|corrected|corrections|encoded|ripped))*\W+by\b",
    r"www\.|https?://|\w\.(org|link|com)/\w",
    r"\[at\]",
    r"\bWEB-?(DL|Rip)\b",
    r"\bSDH\b",
    r"greetings from roNy|missing words added by",
    r"300MBUNiTED|:{2,}|Free Online Movies|SharePirate\.Com|Sub Upload Date|^\W*Sync:",
    r"\bMedia Access Group\b",
)

DEFAULT_PATTERN = re.compile("|".join(f"(?:{p})" for p in PATTERNS), re.IGNORECASE)


@dataclass(frozen=True, slots=True)
class Blacklist(LineProcessor):
    patterns: tuple[re.Pattern[str], ...] = ()

    def matches(self, text: str) -> bool:
        return any(p.search(text) for p in (DEFAULT_PATTERN, *self.patterns))

    def process_line(self, line: Line, /) -> Line | None:
        return None if self.matches(line.text) else line
