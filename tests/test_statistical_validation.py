
import json
import math
import sys
from pathlib import Path

# --------------------------------------------------
# PROJECT PATH CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

# Import after adding project root to Python path
from backend.app.evaluation.statistical_validation import (
    StatisticalValidation,
)

# --------------------------------------------------
# FILE CONFIGURATION
# --------------------------------------------------

INPUT_FILE = (
    BASE_DIR
    / "backend"
    / "storage"
    / "benchmarks"
    / "v4_pro_vs_v4_flash_multilingual_latest.json"
)

OUTPUT_FILE = (
    BASE_DIR
    / "backend"
    / "storage"
    / "benchmarks"
    / "statistical_validation_latest.json"
)
def holm_bonferroni(p_values):
    """
    Apply Holm-Bonferroni correction.

    Returns adjusted p-values in their original order.
    """

    if not p_values:
        return []

    for p in p_values:
        if (
            isinstance(p, bool)
            or not isinstance(p, (int, float))
            or not math.isfinite(p)
            or not 0 <= p <= 1
        ):
            raise ValueError(f"Invalid p-value: {p}")

    total = len(p_values)

    sorted_indices = sorted(
        range(total),
        key=lambda index: p_values[index],
    )

    adjusted = [0.0] * total
    running_max = 0.0

    for rank, original_index in enumerate(sorted_indices):
        multiplier = total - rank

        corrected = min(
            1.0,
            multiplier * p_values[original_index],
        )

        running_max = max(running_max, corrected)
        adjusted[original_index] = running_max

    return adjusted

def load_benchmark():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Benchmark file not found: {INPUT_FILE}"
        )

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    comparison_results = data.get("comparison_results")

    if not isinstance(comparison_results, list):
        raise ValueError(
            "'comparison_results' is missing or is not a list."
        )

    if not comparison_results:
        raise ValueError("No benchmark comparison results found.")

    return comparison_results



def run_validation(comparison_results):
    """Run statistical validation and Holm-Bonferroni correction."""

    validator = StatisticalValidation()
    results = validator.analyze(comparison_results)

    if not results:
        raise ValueError("No statistical results generated.")

    valid_indices = []

    for index, item in enumerate(results):
        analysis = item.get("results", {})
        wilcoxon = analysis.get("wilcoxon", {})

        p_value = wilcoxon.get("raw_p_value")

        if (
            analysis.get("status") == "success"
            and isinstance(p_value, (int, float))
            and not isinstance(p_value, bool)
            and math.isfinite(p_value)
            and 0 <= p_value <= 1
        ):
            valid_indices.append(index)

    if not valid_indices:
        raise ValueError(
            "No valid statistical p-values were generated."
        )

    p_values = [
        results[index]["results"]["wilcoxon"]["raw_p_value"]
        for index in valid_indices
    ]

    adjusted_values = holm_bonferroni(p_values)

    for index, adjusted_p in zip(valid_indices, adjusted_values):
        results[index]["adjusted_p_value"] = adjusted_p
        results[index]["significant_after_correction"] = (
            adjusted_p < 0.05
        )

    return results



def print_results(results):
    """Print nested statistical validation results."""

    print("\n" + "=" * 75)
    print("             VAANIBENCH STATISTICAL VALIDATION")
    print("=" * 75)

    for item in results:
        analysis = item.get("results", {})
        wilcoxon = analysis.get("wilcoxon", {})
        bootstrap = analysis.get("bootstrap", {})
        effect = analysis.get("effect_size", {})

        print(f"\nLanguage: {item.get('language_code', 'unknown')}")
        print(f"Metric: {item.get('metric', 'unknown')}")
        print(f"Status: {analysis.get('status', 'unknown')}")

        if analysis.get("status") != "success":
            print("Reason:", analysis.get("reason", "Not available"))
            continue

        print(
            "Paired observations:",
            analysis.get("paired_observations"),
        )

        print(
            "Unique sentences:",
            analysis.get("unique_sentences"),
        )

        print(
            "Baseline mean:",
            analysis.get("mean_baseline"),
        )

        print(
            "Candidate mean:",
            analysis.get("mean_candidate"),
        )

        print(
            "Sentence-weighted mean difference:",
            analysis.get("sentence_weighted_mean_difference"),
        )

        print(
            "Raw p-value:",
            wilcoxon.get("raw_p_value"),
        )

        print(
            "Holm-adjusted p-value:",
            item.get("adjusted_p_value"),
        )

        print(
            "Significant after correction:",
            item.get("significant_after_correction"),
        )

        print(
            "95% Bootstrap CI:",
            (
                bootstrap.get("lower"),
                bootstrap.get("upper"),
            ),
        )

        print(
            "Matched-pairs rank-biserial:",
            effect.get("matched_pairs_rank_biserial"),
        )

        print(
            "Effect interpretation:",
            effect.get("interpretation"),
        )

    significant = sum(
        item.get("significant_after_correction", False)
        for item in results
    )

    valid = sum(
        item.get("results", {}).get("status") == "success"
        for item in results
    )

    print("\n" + "=" * 75)
    print("MULTIPLE TESTING CORRECTION")
    print("=" * 75)

    print("Total hypotheses:", len(results))
    print("Successful analyses:", valid)
    print("Significant after Holm correction:", significant)
    print("Significance threshold: 0.05")
    print("=" * 75)



def save_report(results):
    """Save the statistical validation report with correct summary."""

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    successful = sum(
        item.get("results", {}).get("status") == "success"
        for item in results
    )

    significant = sum(
        item.get("significant_after_correction", False)
        for item in results
    )

    report = {
        "project": "VaaniBench AI",
        "baseline_model": "bulbul:v4-pro",
        "candidate_model": "bulbul:v4-flash",
        "difference_definition": "candidate_minus_baseline",
        "statistical_method": {
            "paired_test": "Wilcoxon signed-rank",
            "bootstrap": "Sentence-cluster bootstrap",
            "bootstrap_iterations": 10000,
            "multiple_testing_correction": "Holm-Bonferroni",
            "significance_level": 0.05,
        },
        "summary": {
            "total_hypotheses": len(results),
            "successful_analyses": successful,
            "significant_after_correction": significant,
        },
        "results": results,
    }

    temporary_file = OUTPUT_FILE.with_suffix(".tmp")

    with temporary_file.open("w", encoding="utf-8") as file:
        json.dump(
            report,
            file,
            indent=4,
            ensure_ascii=False,
            allow_nan=False,
        )

    temporary_file.replace(OUTPUT_FILE)

    print("\nReport saved successfully:")
    print(OUTPUT_FILE)

    print("\nReport summary:")
    print("Total hypotheses:", len(results))
    print("Successful analyses:", successful)
    print("Significant results:", significant)

def main():
    print("\nStarting VaaniBench statistical validation...")

    print("\nLoading benchmark:")
    print(INPUT_FILE)

    comparison_results = load_benchmark()

    print("Benchmark records:", len(comparison_results))
    print("\nRunning statistical analysis...")

    results = run_validation(comparison_results)


    print_results(results)
    save_report(results)

    print("\nSTATISTICAL VALIDATION COMPLETED SUCCESSFULLY.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print("\nSTATISTICAL VALIDATION FAILED")
        print(f"{type(error).__name__}: {error}")
        raise
