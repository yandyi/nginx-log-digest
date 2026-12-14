import unittest
from pathlib import Path

from digest import summarize


class DigestTest(unittest.TestCase):
    lines = Path(__file__).with_name("sample.txt").read_text().splitlines()

    def test_grouping(self):
        report = summarize(self.lines, 70)
        self.assertEqual(report["top_5xx"], {"/orders": 2})
        self.assertEqual(report["code"], 0)

    def test_threshold(self):
        report = summarize(self.lines[:2] + ["异常行"], 50)
        self.assertEqual(report["code"], 2)
        self.assertEqual(report["skipped"], 1)

    def test_no_data(self):
        self.assertEqual(summarize(["异常行"])["code"], 3)
