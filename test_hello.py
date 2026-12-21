"""Unit tests for hello.py (Issue #1). Uses only the standard library."""

import io
import unittest
from contextlib import redirect_stdout

from hello import hello, main


class HelloTest(unittest.TestCase):
    def test_hello_default(self):
        self.assertEqual(hello(), "Hello, World!")

    def test_hello_with_name(self):
        self.assertEqual(hello("Atlas"), "Hello, Atlas!")

    def test_hello_strips_whitespace(self):
        self.assertEqual(hello("  Atlas  "), "Hello, Atlas!")

    def test_hello_empty_name_falls_back_to_world(self):
        self.assertEqual(hello(""), "Hello, World!")
        self.assertEqual(hello("   "), "Hello, World!")

    def test_main_prints_greeting(self):
        buf = io.StringIO()
        with redirect_stdout(buf):
            main()
        self.assertEqual(buf.getvalue(), "Hello, World!\n")


if __name__ == "__main__":
    unittest.main()
