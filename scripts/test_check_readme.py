import json
import tempfile
import unittest
from pathlib import Path

from scripts.check_readme import load_state_file


class LinkStateTests(unittest.TestCase):
    def test_bad_failure_counts_do_not_discard_other_links(self):
        valid = {"consecutive_failures": 2, "first_failed": "2026-06-01"}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            for count in (None, "1", True, -1, 1.5, [], {}):
                with self.subTest(count=count):
                    bad = {"consecutive_failures": count, "first_failed": "2026-05-01"}
                    path.write_text(json.dumps({"bad": bad, "valid": valid}), encoding="utf-8")
                    state = load_state_file(path)
                    self.assertEqual(state["valid"], valid)
                    self.assertEqual(state["bad"]["consecutive_failures"], 0)
                    self.assertIsNone(state["bad"]["first_failed"])

    def test_invalid_utf8_starts_with_empty_state(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "state.json"
            path.write_bytes(b'{"url": "\xff"}')
            self.assertEqual(load_state_file(path), {})
