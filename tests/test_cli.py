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


def test_invalid_sdh_regex(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit, match="2"):
        main(["movie.srt", "--sdh-regex", "["])
    assert "argument --sdh-regex:" in capsys.readouterr().err
