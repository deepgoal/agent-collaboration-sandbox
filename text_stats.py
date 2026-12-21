"""Lightweight text statistics CLI (Issue #3, ACS-L2-02-PILOT).

Counts characters, words and lines of a text supplied either directly
via ``--text`` or read from a UTF-8 file via ``--file`` (exactly one of
the two is required), and prints the result as JSON to stdout.

Counting rules:
- characters: ``len(text)`` (includes whitespace and newlines)
- words: ``len(text.split())``
- lines: ``len(text.splitlines())`` (empty text is 0 lines)
- files are read with ``newline=""`` so CRLF/CR/LF are preserved
  exactly as stored (``--file`` and ``--text`` agree for identical
  content); files are decoded as ``utf-8`` (not ``utf-8-sig``), so a
  UTF-8 BOM, if present, counts as one character

Errors (invalid arguments, missing file, non-UTF-8 file) are written
to stderr with a non-zero exit code.
"""

import argparse
import json
import sys


def compute_stats(text: str) -> dict:
    """Return character/word/line counts for *text*."""
    return {
        "characters": len(text),
        "words": len(text.split()),
        "lines": len(text.splitlines()),
    }


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Count characters, words and lines in text."
    )
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--text", help="Text to analyse directly.")
    group.add_argument("--file", help="Path to a UTF-8 text file to analyse.")
    return parser.parse_args(argv)


def main(argv=None) -> int:
    args = parse_args(argv)

    if args.file is not None:
        try:
            with open(args.file, encoding="utf-8", newline="") as handle:
                text = handle.read()
        except FileNotFoundError:
            print(f"Error: file not found: {args.file}", file=sys.stderr)
            return 1
        except UnicodeDecodeError as exc:
            print(
                f"Error: file is not valid UTF-8: {args.file} ({exc})",
                file=sys.stderr,
            )
            return 1
        except OSError as exc:
            print(f"Error: cannot read file: {args.file} ({exc})", file=sys.stderr)
            return 1
    else:
        text = args.text

    print(json.dumps(compute_stats(text)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
