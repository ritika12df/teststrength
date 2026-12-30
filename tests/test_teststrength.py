import ast
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import teststrength as ts

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


class TestMutantGeneration(unittest.TestCase):
    def test_finds_faults_in_example(self):
        source = (EXAMPLES / "stats.py").read_text(encoding="utf-8")
        mutants = ts.find_mutants(ast.parse(source))
        self.assertEqual(len(mutants), 10)

    def test_each_mutation_changes_exactly_the_source(self):
        source = "def f(a, b):\n    return a + b\n"
        mutants = ts.find_mutants(ast.parse(source))
        self.assertEqual(len(mutants), 1)
        self.assertIn("a - b", ts.mutated_source(source, 0))

    def test_negative_number_description(self):
        source = "MISSING = -999\n"
        mutants = ts.find_mutants(ast.parse(source))
        self.assertIn("-999 to -1000", mutants[0].description)


class TestEndToEnd(unittest.TestCase):
    def test_weak_tests_score_lower_than_strong(self):
        weak = ts.check(EXAMPLES / "stats.py", EXAMPLES / "test_stats_weak.py")
        strong = ts.check(EXAMPLES / "stats.py", EXAMPLES / "test_stats_strong.py")
        weak_caught = sum(1 for m in weak if m.killed)
        strong_caught = sum(1 for m in strong if m.killed)
        self.assertLess(weak_caught, strong_caught)
        self.assertEqual(strong_caught, len(strong))


if __name__ == "__main__":
    unittest.main()
