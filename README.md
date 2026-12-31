# Subclean

> Simple CLI to instantly enhance your movie & TV show subtitles.

## Installation

```
pip install subclean
```

## Example

```
$ subclean subtitle.srt
12:35:30.337 | INFO | Importing subtitle subtitle.srt
12:35:30.344 | INFO | BlacklistProcessor running
12:35:30.397 | INFO | SDHProcessor running
12:35:30.421 | INFO | DialogProcessor running
12:35:30.426 | INFO | ErrorProcessor running
12:35:30.458 | INFO | LineLengthProcessor running
12:35:30.466 | INFO | Saving subtitle subtitle_clean.srt
```

![before-after](https://github.com/disrupted/subclean/blob/main/docs/img/subclean-diff.png?raw=true)

## Usage

```
usage: subclean [-h] [-v] [-V] [-o OUTPUT | --overwrite] [--processors NAME [NAME ...]] [--blacklist-regex REGEX] [--sdh-regex REGEX] [--line-length LINE_LENGTH] FILE [FILE ...]

positional arguments:
  FILE                  subtitle file to process

options:
  -h, --help            show this help message and exit
  -v, --verbose         increase output verbosity
  -V, --version         show program's version number and exit
  -o, --output OUTPUT   output file (single input only)
  --overwrite           overwrite input file
  --processors NAME [NAME ...]
                        processors to run, in order (default: Blacklist SDH Dialog Error LineLength)
  --blacklist-regex REGEX
                        drop lines with matching text, can be repeated
  --sdh-regex REGEX     remove matching text during SDH processing, can be repeated
  --line-length LINE_LENGTH
                        maximum length when merging short lines (default: 50)
```

`--blacklist-regex` drops entire matching lines. To remove only a sound label and keep
the dialogue, use `subclean movie.srt --sdh-regex '~bell~\s*'`. This turns
`~Bell~ Hello!` into `Hello!`. The SDH processor runs its built-in rules first,
then applies the custom Python regular expressions in the order given,
ignoring case.

By default, the blacklist runs before SDH and drops lines that start or end
with `*`, such as `*bell* Hello!`, even if `--sdh-regex` matches.
