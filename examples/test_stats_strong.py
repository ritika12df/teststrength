"""Strong tests: missing values, empty input, and the exact boundary."""

import unittest

from stats import average, is_warm


class TestStatsStrong(unittest.TestCase):
    def test_average(self):
        self.assertEqual(average([10, 20]), 15)
        self.assertEqual(average([10, 20, 60]), 30)

    def test_average_ignores_missing(self):
        self.assertEqual(average([10, -999, 20]), 15)

    def test_average_all_missing(self):
        self.assertEqual(average([-999, -999]), 0)
        self.assertEqual(average([]), 0)

    def test_is_warm(self):
        self.assertTrue(is_warm(35))
        self.assertFalse(is_warm(30))   # boundary: 30 is not above 30
        self.assertTrue(is_warm(31))    # just above the boundary
        self.assertFalse(is_warm(10))


if __name__ == "__main__":
    unittest.main()
