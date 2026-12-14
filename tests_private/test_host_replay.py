"""Private corpus regression test; excluded from public test discovery."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "scripts"))
from private_host_replay import controls  # noqa: E402


class StrictReplayControls(unittest.TestCase):
    def test_positive_and_altered_log(self):
        result = controls()
        self.assertEqual(result["status"], "NEGATIVE_CONTROL_REPRODUCED")
        self.assertEqual(result["cli"]["positive"]["host_calls_consumed"], 219)
        self.assertEqual(result["cli"]["negative"]["exit_code"], 3)
        self.assertEqual(result["first_divergence"]["event_sequence"], 160)
        self.assertEqual(result["first_divergence"]["host_ordinal_one_based"], 156)
        self.assertFalse(result["first_divergence"]["arguments_equal"])


if __name__ == "__main__":
    unittest.main()
