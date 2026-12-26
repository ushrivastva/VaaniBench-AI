
import math
import statistics


def calculate_statistics(values: list) -> dict:
    """
    Calculate descriptive statistics for benchmark measurements.

    Invalid, non-numeric, NaN and infinite values are excluded.
    """

    valid_values = []

    for value in values:

        if isinstance(value, bool):
            continue

        if not isinstance(value, (int, float)):
            continue

        if not math.isfinite(value):
            continue

        valid_values.append(float(value))

    if not valid_values:
        return {
            "count": 0,
            "mean": None,
            "median": None,
            "std_dev": None,
            "p95": None,
            "min": None,
            "max": None
        }

    sorted_values = sorted(valid_values)

    count = len(sorted_values)

    mean = statistics.mean(sorted_values)
    median = statistics.median(sorted_values)

    std_dev = (
        statistics.stdev(sorted_values)
        if count > 1
        else 0.0
    )

    p95_index = max(
        0,
        math.ceil(0.95 * count) - 1
    )

    return {
        "count": count,
        "mean": round(mean, 4),
        "median": round(median, 4),
        "std_dev": round(std_dev, 4),
        "p95": round(sorted_values[p95_index], 4),
        "min": round(sorted_values[0], 4),
        "max": round(sorted_values[-1], 4)
    }
