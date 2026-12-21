"""Unit and CLI tests for text_stats.py (Issue #3). Standard library only."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from text_stats import compute_stats

SCRIPT = Path(__file__).resolve().parent / "text_stats.py"


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args],
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class ComputeStatsTest(unittest.TestCase):
    def test_plain_english_text(self):
        self.assertEqual(
            compute_stats("Hello World"),
            {"characters": 11, "words": 2, "lines": 1},
        )

    def test_empty_text_is_all_zero(self):
        self.assertEqual(
            compute_stats(""), {"characters": 0, "words": 0, "lines": 0}
        )

    def test_multiline_text(self):
        self.assertEqual(
            compute_stats("one\ntwo three\nfour"),
            {"characters": 18, "words": 4, "lines": 3},
        )

    def test_trailing_newline_does_not_add_line(self):
        # str.splitlines(): "a\nb\n" is 2 lines.
        self.assertEqual(
            compute_stats("a\nb\n"), {"characters": 4, "words": 2, "lines": 2}
        )

    def test_unicode_text_counts_python_string_length(self):
        # Each CJK char / accented char is one Python character.
        self.assertEqual(
            compute_stats("你好 世界"),
            {"characters": 5, "words": 2, "lines": 1},
        )
        self.assertEqual(
            compute_stats("héllo 🌍"),
            {"characters": 7, "words": 2, "lines": 1},
        )

    def test_whitespace_only_has_no_words(self):
        self.assertEqual(
            compute_stats("  \n  "), {"characters": 5, "words": 0, "lines": 2}
        )


class CliTest(unittest.TestCase):
    def test_text_argument_outputs_json_to_stdout(self):
        result = run_cli("--text", "Hello World")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {"characters": 11, "words": 2, "lines": 1},
        )
        self.assertEqual(result.stderr, "")

    def test_empty_text_argument_is_accepted(self):
        result = run_cli("--text", "")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {"characters": 0, "words": 0, "lines": 0},
        )

    def test_multiline_and_unicode_via_text_argument(self):
        result = run_cli("--text", "你好\n世界 🌍")
        self.assertEqual(result.returncode, 0, result.stderr)
        # 你好(2) + \n(1) + 世界(2) + space(1) + 🌍(1) = 7
        self.assertEqual(
            json.loads(result.stdout),
            {"characters": 7, "words": 3, "lines": 2},
        )

    def test_file_argument_reads_utf8_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sample.txt"
            # Byte-explicit LF fixture: Path.write_text would translate
            # "\n" to CRLF on Windows and make the expectation ambiguous.
            path.write_bytes("Hello 世界\nsecond line\n".encode("utf-8"))
            result = run_cli("--file", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        # chars: "Hello 世界"=8? H e l l o(5)+space(1)+世界(2)=8, \n=1,
        # "second line"=11, \n=1 -> 21; words 4; lines 2
        self.assertEqual(
            json.loads(result.stdout),
            {"characters": 21, "words": 4, "lines": 2},
        )

    def test_file_argument_preserves_crlf_bytes(self):
        # Argus F1 regression: CRLF must not be normalised away, so
        # --file and --text give identical results for the same content,
        # and 'characters' counts the '\r' of every CRLF.
        cases = [
            (b"a\r\nb", {"characters": 4, "words": 2, "lines": 2}),
            (
                b"Hello\r\nWorld\r\n",
                {"characters": 14, "words": 2, "lines": 2},
            ),
            (b"\r\n", {"characters": 2, "words": 0, "lines": 1}),
        ]
        for data, expected in cases:
            with self.subTest(data=data):
                with tempfile.TemporaryDirectory() as tmp:
                    path = Path(tmp) / "crlf.txt"
                    path.write_bytes(data)
                    by_file = run_cli("--file", str(path))
                self.assertEqual(by_file.returncode, 0, by_file.stderr)
                self.assertEqual(json.loads(by_file.stdout), expected)
                by_text = run_cli("--text", data.decode("utf-8"))
                self.assertEqual(by_text.returncode, 0, by_text.stderr)
                self.assertEqual(json.loads(by_text.stdout), expected)

    def test_file_argument_counts_bom_as_character(self):
        # Argus F2 clarification (pinned contract): files are decoded
        # with encoding="utf-8" (not "utf-8-sig"), so a UTF-8 BOM
        # (\ufeff) is one character and stays attached to the first word.
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bom.txt"
            path.write_bytes(b"\xef\xbb\xbfHello World")
            result = run_cli("--file", str(path))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(
            json.loads(result.stdout),
            {"characters": 12, "words": 2, "lines": 1},
        )

    def test_missing_file_errors_to_stderr_with_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            missing = Path(tmp) / "nope.txt"
            result = run_cli("--file", str(missing))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertIn("nope.txt", result.stderr)

    def test_non_utf8_file_errors_to_stderr_with_nonzero_exit(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.txt"
            path.write_bytes(b"\xff\xfe not utf-8 \x80")
            result = run_cli("--file", str(path))
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotEqual(result.stderr.strip(), "")

    def test_both_text_and_file_are_rejected(self):
        result = run_cli("--text", "hi", "--file", "whatever.txt")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotEqual(result.stderr.strip(), "")

    def test_neither_text_nor_file_is_rejected(self):
        result = run_cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, "")
        self.assertNotEqual(result.stderr.strip(), "")


if __name__ == "__main__":
    unittest.main()
