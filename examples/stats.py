"""Example research helper: average that ignores missing readings.

Missing readings are recorded as -999 by the instrument.
"""

MISSING = -999


def average(readings):
    """Return the average of readings, ignoring missing values."""
    valid = [r for r in readings if r != MISSING]
    if len(valid) == 0:
        return 0
    total = 0
    for value in valid:
        total = total + value
    return total / len(valid)


def is_warm(temperature):
    """A reading counts as warm above 30 degrees."""
    return temperature > 30
