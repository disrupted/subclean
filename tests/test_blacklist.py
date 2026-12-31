import re

import pytest

from subclean.processors import Blacklist, run


@pytest.mark.parametrize(
    "line",
    [
        "Advertise your product or brand here",
        "contact www.OpenSubtitles.org today",
        "Subtitles by username",
        "- Synced & corrected by username -",
        "Sync and corrections by username",
        "Captioned by",
        "Media Access Group at WGBH",
        "Untertitel: username",
        "Show.S01E01.1080p.WEB-DL",
        "[http://example.com]",
        "http://foo.network",
        "Visit https://another-example.com",
        "twitter.com/username",
    ],
)
def test_matches(line: str) -> None:
    assert Blacklist().matches(line)


@pytest.mark.parametrize(
    "line",
    [
        "I'll see you tomorrow.",
        "Did you turn on the subtitles?",
        "provided by",
        "The version by Hendrix is better.",
        "ripped by sharks.",
        "She works at amazon.com.",
        "Hello.Come in.",
        "I bought a new HDTV.",
        "I work for Warner Bros.",
        "What's the episode title?",
        "Season 2 Episode 3",
    ],
)
def test_keeps_regular_dialog(line: str) -> None:
    assert not Blacklist().matches(line)


def test_extra_patterns() -> None:
    assert Blacklist((re.compile("foo"), re.compile("baz"))).matches("foo bar")
    assert not Blacklist().matches("foo bar")


def test_removes_ads(load) -> None:
    cues = load("sub_ads.srt")
    assert len(cues) == 3
    assert run(cues, [("Blacklist", Blacklist())]) == []
