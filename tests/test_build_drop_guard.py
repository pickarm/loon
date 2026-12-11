"""Regression checks for one-time ruleset baseline reset drop guard."""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build


class BuildDropGuardTest(unittest.TestCase):
    def test_skips_drop_check_when_previous_predates_reset(self):
        item = {
            "path": "China/ChinaIP.list",
            "baseline_reset_before": "2026-12-05T00:00:00+00:00",
        }
        self.assertTrue(
            build.should_skip_drop_check("2026-12-03T19:44:03.828325+00:00", item)
        )

    def test_enforces_drop_check_after_reset_date(self):
        item = {
            "path": "China/ChinaIP.list",
            "baseline_reset_before": "2026-12-05T00:00:00+00:00",
        }
        self.assertFalse(
            build.should_skip_drop_check("2026-12-12T00:00:00+00:00", item)
        )

    def test_enforces_drop_check_when_missing_or_invalid_timestamp(self):
        self.assertFalse(
            build.should_skip_drop_check(
                "2026-12-03T19:44:03.828325+00:00",
                {"path": "China/ChinaIP.list"},
            )
        )
        self.assertFalse(
            build.should_skip_drop_check(
                "",
                {"baseline_reset_before": "2026-12-05T00:00:00+00:00"},
            )
        )
        self.assertFalse(
            build.should_skip_drop_check(
                "not-a-timestamp",
                {"baseline_reset_before": "2026-12-05T00:00:00+00:00"},
            )
        )


if __name__ == "__main__":
    unittest.main()
