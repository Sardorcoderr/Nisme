"""Regression tests for tempo selection; no TTS requests or media files."""
import unittest

from dubbing import _choose_tempo, HARD_MAX_SPEEDUP, MIN_SLOWDOWN


class TempoTests(unittest.TestCase):
    def test_use_available_silence_at_natural_speed(self):
        self.assertEqual(_choose_tempo(1.4, 1.0, 1.5), 1.0)

    def test_only_speed_up_as_much_as_needed(self):
        self.assertAlmostEqual(_choose_tempo(1.8, 1.0, 1.5), 1.2)

    def test_no_extra_space(self):
        self.assertAlmostEqual(_choose_tempo(1.3, 1.0, 1.0), 1.3)

    def test_hard_limit(self):
        self.assertEqual(_choose_tempo(5.0, 1.0, 1.0), HARD_MAX_SPEEDUP)

    def test_short_clip(self):
        self.assertEqual(_choose_tempo(0.5, 1.0, 1.5), MIN_SLOWDOWN)

    def test_empty_clip(self):
        self.assertEqual(_choose_tempo(0.0, 1.0, 1.5), 1.0)


if __name__ == "__main__":
    unittest.main()
