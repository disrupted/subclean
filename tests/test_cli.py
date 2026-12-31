import shutil
from pathlib import Path

import pytest

from subclean.cli import main

SUBS = Path(__file__).parent / "subs"


@pytest.mark.parametrize(
    "input_path", sorted(SUBS.glob("*.input.srt")), ids=lambda p: p.name
)
def test_reference_output(input_path: Path, tmp_path: Path) -> None:
    ref_path = input_path.with_name(input_path.name.replace(".input.", ".ref."))
    output = tmp_path / "out.srt"
    main([str(input_path), "-o", str(output)])
    assert output.read_text() == ref_path.read_text()


def test_default_output_path(tmp_path: Path) -> None:
    source = tmp_path / "movie.srt"
    shutil.copy(SUBS.parent / "resources" / "sub_ads.srt", source)
    main([str(source)])
    assert (tmp_path / "movie_clean.srt").exists()


def test_overwrite(tmp_path: Path) -> None:
    source = tmp_path / "movie.srt"
    shutil.copy(SUBS.parent / "resources" / "sub_ads.srt", source)
    main([str(source), "--overwrite"])
    assert source.read_text() == ""


def test_output_requires_single_file(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        main(["a.srt", "b.srt", "-o", str(tmp_path / "out.srt")])


def test_unsupported_format_fails(tmp_path: Path) -> None:
    source = tmp_path / "movie.ass"
    source.write_text("")
    with pytest.raises(SystemExit, match="1"):
        main([str(source)])


def test_sdh_regex_preserves_dialogue(tmp_path: Path) -> None:
    source = tmp_path / "movie.srt"
    timing = "00:00:01,000 --> 00:00:02,000"
    source.write_text(
        f"1\n{timing}\n~bell~Hello ~tap~there!~bell~\n\n"
        "2\n00:00:03,000 --> 00:00:04,000\n~bell~\n\n"
    )
    main([str(source), "--sdh-regex", r"~bell~", "--sdh-regex", r"~t.p~"])
    assert (
        tmp_path / "movie_clean.srt"
    ).read_text() == f"1\n{timing}\nHello there!\n\n"


@pytest.mark.parametrize(
    ("line", "expected"),
    [
        ("- ~bell~", ""),
        ("~bell~ I KNOW", "I KNOW"),
        ("~Bell~ Hello!", "Hello!"),
    ],
)
def test_sdh_regex_removes_sound_label(
    tmp_path: Path, line: str, expected: str
) -> None:
    source = tmp_path / "movie.srt"
    timing = "00:00:01,000 --> 00:00:02,000"
    source.write_text(f"1\n{timing}\n{line}\n\n")
    main([str(source), "--sdh-regex", r"~bell~\s*"])
    output = (tmp_path / "movie_clean.srt").read_text()
    assert output == (f"1\n{timing}\n{expected}\n\n" if expected else "")


def test_sdh_regex_requires_sdh_processor(tmp_path: Path) -> None:
    source = tmp_path / "movie.srt"
    source.write_text("1\n00:00:01,000 --> 00:00:02,000\n~bell~Hello!\n\n")
    main([str(source), "--processors", "Blacklist", "--sdh-regex", "~bell~"])
    assert (tmp_path / "movie_clean.srt").read_text() == source.read_text()


@pytest.mark.parametrize("option", ["--blacklist-regex", "--sdh-regex"])
def test_invalid_regex(option: str, capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        main(["movie.srt", option, "["])
    assert f"argument {option}:" in capsys.readouterr().err


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("<i>[bell]\nHello!</i>", "<i>Hello!</i>"),
        ("<i>- Hello!\n- [bell]</i>", "<i>- Hello!</i>"),
        ("<i>- ~bell~\n- Hello!</i>", "<i>- Hello!</i>"),
        ("<i>~bell~</i>\nHello!", "Hello!"),
        ("<i>[bell] [tap]</i>\nHello!", "Hello!"),
        ("Hello\n<i></i>\nthere!", "Hello there!"),
        ("<i>\nHello\nthere!</i>", "<i>Hello there!</i>"),
        ("- [bell] [tap]\n- Hello!", "- Hello!"),
        ("{\\an8}[bell]\nHello!", "{\\an8}Hello!"),
        ("<i>an ad\nHello!</i>", "<i>Hello!</i>"),
        ("AN AD", ""),
        ("*bell* Hello!", "Hello!"),
        ("Hello! *bell*", "Hello!"),
        ("<i>*bell*: Hello!</i>", "<i>Hello!</i>"),
        ("- *bell*\n- Hello!", "- Hello!"),
        ("** Subs by foo **", ""),
        ("***", ""),
        ("What the f***", "What the f***"),
        ("F*** you, you f***ing idiot!", "F*** you, you f***ing idiot!"),
        ("Oh, s**t! That is b*******", "Oh, s**t! That is b*******"),
        ("* Hello there", "* Hello there"),
        ("*sighs* I know. *laughs*", "I know."),
        ("*bell* What the f***", "What the f***"),
        ("[sighs] I know. [laughs]", "I know."),
        ("- [sighs] No [sobs] yes [laughs]", "- No yes"),
        ("<i>[sighs] No</i> [sobs]", "<i>No</i>"),
        ("[sighs] JOHN: No [sobs]", "No"),
        ("[man]: It's 5:30 now. [sighs]", "It's 5:30 now."),
    ],
)
def test_removed_text(tmp_path: Path, text: str, expected: str) -> None:
    source = tmp_path / "movie.srt"
    timing = "00:00:01,000 --> 00:00:02,000"
    source.write_text(f"1\n{timing}\n{text}\n\n")
    main([str(source), "--sdh-regex", "~bell~", "--blacklist-regex", "^an ad$"])
    output = (tmp_path / "movie_clean.srt").read_text()
    assert output == (f"1\n{timing}\n{expected}\n\n" if expected else "")
