#!/usr/bin/env python3
"""TestStrength prototype: would your tests notice if the code were wrong?

It introduces small faults (mutants) into a Python source file, runs your
test file against each mutated version, and reports in plain language which
faults your tests caught and which they missed.

Usage:
    python teststrength.py SOURCE.py TEST_FILE.py [--timeout SECONDS]

The test file should import the source module by its file name, e.g. for
stats.py:  from stats import average
Tests are run with Python's built-in unittest discovery on that one file,
so both unittest-style and plain assert-style test functions wrapped in a
TestCase work. No third-party packages are needed.
"""

import argparse
import ast
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

# Fault types: what to change, and how to describe it in plain language.
BINOP_SWAPS = {
    ast.Add: (ast.Sub, "changed + to -"),
    ast.Sub: (ast.Add, "changed - to +"),
    ast.Mult: (ast.Div, "changed * to /"),
    ast.Div: (ast.Mult, "changed / to *"),
}
COMPARE_SWAPS = {
    ast.Gt: (ast.Lt, "changed > to <"),
    ast.Lt: (ast.Gt, "changed < to >"),
    ast.GtE: (ast.LtE, "changed >= to <="),
    ast.LtE: (ast.GtE, "changed <= to >="),
    ast.Eq: (ast.NotEq, "changed == to !="),
    ast.NotEq: (ast.Eq, "changed != to =="),
}
BOOLOP_SWAPS = {
    ast.And: (ast.Or, "changed 'and' to 'or'"),
    ast.Or: (ast.And, "changed 'or' to 'and'"),
}


class Mutant:
    def __init__(self, index, line, description):
        self.index = index          # which mutation site, in walk order
        self.line = line
        self.description = description
        self.killed = None          # True = tests noticed, False = survived
        self.snippet = ""            # the source line, for the report


def _sites(tree):
    """Mutation-site nodes with their parents, in ast.walk order."""
    parents = {}
    for node in ast.walk(tree):
        for child in ast.iter_child_nodes(node):
            parents[child] = node
    sites = []
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and type(node.op) in BINOP_SWAPS:
            sites.append((node, parents.get(node)))
        elif isinstance(node, ast.Compare) and len(node.ops) == 1 \
                and type(node.ops[0]) in COMPARE_SWAPS:
            sites.append((node, parents.get(node)))
        elif isinstance(node, ast.BoolOp) and type(node.op) in BOOLOP_SWAPS:
            sites.append((node, parents.get(node)))
        elif isinstance(node, ast.Constant) and isinstance(node.value, (bool, int, float)):
            sites.append((node, parents.get(node)))
    return sites


def _describe(node, parent):
    if isinstance(node, ast.BinOp):
        return BINOP_SWAPS[type(node.op)][1]
    if isinstance(node, ast.Compare):
        return COMPARE_SWAPS[type(node.ops[0])][1]
    if isinstance(node, ast.BoolOp):
        return BOOLOP_SWAPS[type(node.op)][1]
    if isinstance(node.value, bool):
        return f"changed {node.value} to {not node.value}"
    if isinstance(parent, ast.UnaryOp) and isinstance(parent.op, ast.USub):
        return f"changed the number {-node.value} to {-(node.value + 1)}"
    return f"changed the number {node.value} to {node.value + 1}"


def find_mutants(tree):
    """List every fault we can introduce, in a stable order."""
    return [Mutant(i, node.lineno, _describe(node, parent))
            for i, (node, parent) in enumerate(_sites(tree))]


def mutated_source(source_text, target_index):
    """Return source text with exactly one fault introduced."""
    tree = ast.parse(source_text)
    node, _parent = _sites(tree)[target_index]
    if isinstance(node, ast.BinOp):
        node.op = BINOP_SWAPS[type(node.op)][0]()
    elif isinstance(node, ast.Compare):
        node.ops[0] = COMPARE_SWAPS[type(node.ops[0])][0]()
    elif isinstance(node, ast.BoolOp):
        node.op = BOOLOP_SWAPS[type(node.op)][0]()
    elif isinstance(node.value, bool):
        node.value = not node.value
    else:
        node.value = node.value + 1
    ast.fix_missing_locations(tree)
    return ast.unparse(tree)


def run_tests(source_path, source_text, test_path, timeout):
    """Run the test file against one version of the source. True = passed."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        (tmp / source_path.name).write_text(source_text, encoding="utf-8")
        shutil.copy(test_path, tmp / test_path.name)
        try:
            result = subprocess.run(
                [sys.executable, "-m", "unittest", test_path.stem, "-v"],
                cwd=tmp, capture_output=True, text=True, timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return False  # a hang is a failure the tests would surface
        return result.returncode == 0


def check(source_path, test_path, timeout=15):
    source_text = Path(source_path).read_text(encoding="utf-8")
    mutants = find_mutants(ast.parse(source_text))
    lines = source_text.splitlines()
    for m in mutants:
        if 1 <= m.line <= len(lines):
            m.snippet = lines[m.line - 1].strip()

    if not run_tests(Path(source_path), source_text, Path(test_path), timeout):
        print("Your tests do not pass on the original code, so there is "
              "nothing to measure yet. Fix that first, then run me again.")
        return None

    for mutant in mutants:
        broken = mutated_source(source_text, mutant.index)
        passed = run_tests(Path(source_path), broken, Path(test_path), timeout)
        mutant.killed = not passed
    return mutants


def report(mutants, source_name):
    killed = [m for m in mutants if m.killed]
    survived = [m for m in mutants if not m.killed]
    total = len(mutants)
    score = round(100 * len(killed) / total) if total else 0

    print(f"TestStrength report for {source_name}")
    print(f"Faults introduced: {total}")
    print(f"Faults your tests caught: {len(killed)}")
    print(f"Test-strength score: {score}%")
    print()
    if survived:
        print("Your tests would NOT notice these mistakes:")
        for m in survived:
            where = f"Line {m.line} ({m.snippet})" if m.snippet else f"Line {m.line}"
            print(f"  - {where}: {m.description}")
        print()
        print("Each line above is a place where the code could be wrong "
              "and your tests would still pass. Add a test that checks "
              "that exact behaviour.")
    else:
        print("Your tests caught every fault I introduced. "
              "That is a strong test suite for code this size.")
    print()
    print("Note: a high score means your tests notice small changes. "
          "It does not prove the code, or the science behind it, is correct.")
    return score


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("source", help="Python file to introduce faults into")
    parser.add_argument("tests", help="Test file that imports the source module")
    parser.add_argument("--timeout", type=int, default=15,
                        help="Seconds allowed per test run (default 15)")
    args = parser.parse_args(argv)

    mutants = check(args.source, args.tests, args.timeout)
    if mutants is None:
        return 2
    if not mutants:
        print("I found no places to introduce a fault in that file.")
        return 0
    report(mutants, Path(args.source).name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
