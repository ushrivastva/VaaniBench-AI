
import json
import math
from pathlib import Path

import pytest


BASE_DIR = Path(__file__).resolve().parent.parent

REPORT_FILE = (
    BASE_DIR
    / "backend"
    / "storage"
    / "benchmarks"
    / "statistical_validation_latest.json"
)


@pytest.fixture(scope="module")
def report():
    assert REPORT_FILE.exists(), (
        f"Statistical report not found: {REPORT_FILE}. "
        "Run tests/test_statistical_validation.py first."
    )

    with REPORT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    return data


@pytest.fixture(scope="module")
def results(report):
    return report["results"]


def test_report_has_correct_project_metadata(report):
    assert report["project"] == "VaaniBench AI"
    assert report["baseline_model"] == "bulbul:v4-pro"
    assert report["candidate_model"] == "bulbul:v4-flash"
    assert report["difference_definition"] == "candidate_minus_baseline"


def test_report_contains_16_hypotheses(results):
    assert len(results) == 16


def test_all_analyses_completed(results):
    assert all(
        item["results"]["status"] == "success"
        for item in results
    )


def test_all_results_have_valid_raw_p_values(results):
    for item in results:
        p_value = item["results"]["wilcoxon"]["raw_p_value"]

        assert isinstance(p_value, (int, float))
        assert not isinstance(p_value, bool)
        assert math.isfinite(p_value)
        assert 0 <= p_value <= 1


def test_all_results_have_valid_adjusted_p_values(results):
    for item in results:
        p_value = item["adjusted_p_value"]

        assert isinstance(p_value, (int, float))
        assert math.isfinite(p_value)
        assert 0 <= p_value <= 1


def test_holm_adjusted_p_values_are_not_smaller_than_raw(results):
    for item in results:
        raw = item["results"]["wilcoxon"]["raw_p_value"]
        adjusted = item["adjusted_p_value"]

        assert adjusted >= raw - 1e-12


def test_significance_flags_match_adjusted_p_values(results):
    for item in results:
        expected = item["adjusted_p_value"] < 0.05

        assert item["significant_after_correction"] is expected


def test_exactly_six_results_are_significant(results):
    significant = [
        item
        for item in results
        if item["significant_after_correction"]
    ]

    assert len(significant) == 6


def test_significant_results_are_expected(results):
    significant = {
        (item["language_code"], item["metric"])
        for item in results
        if item["significant_after_correction"]
    }

    expected = {
        ("hi-IN", "tts_latency"),
        ("ta-IN", "tts_latency"),
        ("ta-IN", "asr_latency"),
        ("bn-IN", "tts_latency"),
        ("bn-IN", "asr_latency"),
        ("en-IN", "tts_latency"),
    }

    assert significant == expected


def test_each_language_has_all_four_metrics(results):
    expected_metrics = {
        "wer",
        "cer",
        "tts_latency",
        "asr_latency",
    }

    languages = {
        "hi-IN",
        "ta-IN",
        "bn-IN",
        "en-IN",
    }

    for language in languages:
        actual_metrics = {
            item["metric"]
            for item in results
            if item["language_code"] == language
        }

        assert actual_metrics == expected_metrics


def test_each_analysis_uses_50_unique_sentences(results):
    for item in results:
        analysis = item["results"]

        assert analysis["unique_sentences"] == 50
        assert analysis["paired_observations"] == 150


def test_bootstrap_uses_sentence_clusters(results):
    for item in results:
        bootstrap = item["results"]["bootstrap"]

        assert bootstrap["bootstrap_iterations"] == 10000
        assert bootstrap["cluster_count"] == 50
        assert bootstrap["resampling_unit"] == "sentence"
        assert bootstrap["weighting"] == "equal_weight_per_sentence"


def test_wilcoxon_uses_sentence_as_unit_of_analysis(results):
    for item in results:
        wilcoxon = item["results"]["wilcoxon"]

        assert wilcoxon["unit_of_analysis"] == "sentence"


def test_effect_sizes_are_finite(results):
    for item in results:
        effect = item["results"]["effect_size"]
        value = effect["matched_pairs_rank_biserial"]

        assert math.isfinite(value)
        assert -1 <= value <= 1


def test_report_summary_matches_results(report, results):
    summary = report["summary"]

    successful = sum(
        item["results"]["status"] == "success"
        for item in results
    )

    significant = sum(
        item["significant_after_correction"]
        for item in results
    )

    assert summary["total_hypotheses"] == 16
    assert summary["successful_analyses"] == successful
    assert summary["significant_after_correction"] == significant


def test_statistical_method_metadata(report):
    method = report["statistical_method"]

    assert method["paired_test"] == "Wilcoxon signed-rank"
    assert method["bootstrap"] == "Sentence-cluster bootstrap"
    assert method["bootstrap_iterations"] == 10000
    assert method["multiple_testing_correction"] == "Holm-Bonferroni"
    assert method["significance_level"] == 0.05
