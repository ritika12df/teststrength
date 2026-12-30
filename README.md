# TestStrength (prototype)

**Does this test actually test anything?**

AI assistants now write both the code and the tests for the code. When the
same system writes both, a test can pass while checking almost nothing: if
the AI misunderstood the task, the test often shares the misunderstanding.

TestStrength is a small, free, open-source checker that answers one plain
question about a Python project's tests: *if the code were wrong, would
these tests notice?* It deliberately introduces small faults into the code
— changing `+` to `-`, `>` to `<`, `==` to `!=`, a number to the next
number — runs your tests against each broken version, and reports in plain
language which mistakes your tests would **not** notice.

## Try it (no installation, no dependencies)

You need Python 3.9 or newer. Nothing else.

```bash
python teststrength.py examples/stats.py examples/test_stats_weak.py
```

The example is a research helper that averages instrument readings and
ignores missing values (recorded as `-999`). The weak test file checks one
happy-path case, the kind of test an AI assistant often writes. Output:

```
TestStrength report for stats.py
Faults introduced: 10
Faults your tests caught: 6
Test-strength score: 60%

Your tests would NOT notice these mistakes:
  - Line 6 (MISSING = -999): changed the number -999 to -1000
  - Line 12 (if len(valid) == 0:): changed the number 0 to 1
  - Line 13 (return 0): changed the number 0 to 1
  - Line 22 (return temperature > 30): changed the number 30 to 31
```

In other words: the weak tests never check missing values, empty input, or
the exact temperature boundary — so those parts of the code could be wrong
and every test would still pass.

Now the strong test file, which checks exactly those cases:

```bash
python teststrength.py examples/stats.py examples/test_stats_strong.py
```

```
Test-strength score: 100%
Your tests caught every fault I introduced.
```

## Use it on your own code

```bash
python teststrength.py your_module.py your_test_file.py
```

The test file should import the module by its file name
(`from your_module import ...`) and use Python's built-in `unittest`.
If your tests do not pass on the original code, TestStrength says so and
stops — there is nothing to measure yet.

## What this prototype is and is not

This is a working prototype, built to prove the core loop: introduce a
fault, run the tests, report in plain language. It currently handles one
Python file at a time and five fault types (arithmetic, comparison,
boolean, true/false, and numbers). Some introduced faults may not change
behaviour (equivalent mutants), so a surviving fault is a prompt to look,
not proof that a test is missing.

The planned full version adds: whole-project runs with sampling for speed,
a GitHub Action, suggested missing checks written for non-specialists, an
open benchmark of how strong AI-written tests are across real research
projects, and English/Hindi tutorials.

A high score means your tests notice small changes. It does not prove the
code, or the science behind it, is correct.

## Run the prototype's own tests

```bash
python -m unittest discover tests
```

## About

Built by Ritika Srivastava, an independent builder based in India.
Related work: [TestPilot AI](https://github.com/ritika12df/Build-with-AI-Challenge),
an autonomous website-testing agent — the same instinct: do not trust that
software works, go and check.

## Licence

MIT — see [LICENSE](LICENSE).
