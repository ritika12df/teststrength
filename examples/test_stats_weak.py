"""Weak tests: they pass, but check very little.

This is the kind of test an AI assistant often writes when it shares the
code's assumptions: one happy-path case, no missing values, no boundary.
"""

import unittest

from stats import average, is_warm


class TestStatsWeak(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average([10, 20]), 15)

    def test_is_warm(self):
        self.assertTrue(is_warm(35))


if __name__ == "__main__":
    unittest.main()
