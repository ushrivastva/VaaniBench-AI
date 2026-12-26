
import pytest

from backend.app.evaluation.recommendation_reliability import (
    RecommendationReliability,
)


# ---------------------------------------------------------
# TEST HELPERS
# ---------------------------------------------------------

def make_result(
    test_id="test_001",
    repetition=1,
    language_code="hi-IN",
    status="completed",
    wer=2.0,
    cer=1.0,
    tts_latency=0.5,
    asr_latency=0.3,
):
    return {
        "id": test_id,
        "repetition": repetition,
        "language_code": language_code,
        "status": status,
        "wer": (
            {"wer_percentage": wer}
            if wer is not None else None
        ),
        "cer": (
            {"cer_percentage": cer}
            if cer is not None else None
        ),
        "tts_latency_seconds": tts_latency,
        "asr_latency_seconds": asr_latency,
    }


def make_comparison(model, results):
    return {
        "model": model,
        "speaker": "shubh_enhi_ads",
        "results": results,
    }


def make_paired_comparisons(
    count=1,
    language_code="hi-IN",
    baseline_values=None,
    candidate_values=None,
):
    baseline_results = []
    candidate_results = []

    for index in range(count):
        baseline_metrics = (
            baseline_values[index]
            if baseline_values is not None
            else {}
        )

        candidate_metrics = (
            candidate_values[index]
            if candidate_values is not None
            else {}
        )

        baseline_results.append(
            make_result(
                test_id=f"test_{index:03}",
                language_code=language_code,
                **baseline_metrics,
            )
        )

        candidate_results.append(
            make_result(
                test_id=f"test_{index:03}",
                language_code=language_code,
                **candidate_metrics,
            )
        )

    return [
        make_comparison("bulbul:v4-pro", baseline_results),
        make_comparison("bulbul:v4-flash", candidate_results),
    ]


# ---------------------------------------------------------
# EXTRACT METRIC TESTS
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "metric,value",
    [
        ("wer", 2.5),
        ("cer", 1.2),
    ],
)
def test_extract_metric_returns_percentage(metric, value):
    result = {
        metric: {
            f"{metric}_percentage": value
        }
    }

    assert (
        RecommendationReliability.extract_metric(
            result, metric
        )
        == value
    )


@pytest.mark.parametrize("metric", ["wer", "cer"])
def test_extract_metric_returns_none_when_metric_missing(metric):
    assert (
        RecommendationReliability.extract_metric(
            {}, metric
        )
        is None
    )


@pytest.mark.parametrize("metric", ["wer", "cer"])
def test_extract_metric_returns_none_when_metric_data_is_empty(metric):
    result = {metric: {}}

    assert (
        RecommendationReliability.extract_metric(
            result, metric
        )
        is None
    )


@pytest.mark.parametrize(
    "metric,key,value",
    [
        ("tts_latency", "tts_latency_seconds", 0.5),
        ("asr_latency", "asr_latency_seconds", 0.3),
    ],
)
def test_extract_metric_returns_latency(metric, key, value):
    result = {key: value}

    assert (
        RecommendationReliability.extract_metric(
            result, metric
        )
        == value
    )


def test_extract_metric_preserves_zero_latency():
    result = {"tts_latency_seconds": 0}

    assert (
        RecommendationReliability.extract_metric(
            result, "tts_latency"
        )
        == 0
    )


def test_extract_metric_returns_none_for_missing_latency():
    assert (
        RecommendationReliability.extract_metric(
            {}, "tts_latency"
        )
        is None
    )


# ---------------------------------------------------------
# COMPARE VALUES TESTS
# ---------------------------------------------------------

@pytest.mark.parametrize(
    "baseline,candidate,expected",
    [
        (10, 5, "win"),
        (5, 10, "loss"),
        (5, 5, "tie"),
        (0.5, 0.3, "win"),
        (0.3, 0.5, "loss"),
    ],
)
def test_compare_values(baseline, candidate, expected):
    assert (
        RecommendationReliability.compare_values(
            baseline, candidate
        )
        == expected
    )


# ---------------------------------------------------------
# SUMMARIZE OUTCOMES TESTS
# ---------------------------------------------------------

def test_summarize_outcomes_calculates_correct_counts():
    outcomes = [
        "win",
        "win",
        "loss",
        "tie",
        "win",
        "loss",
    ]

    result = RecommendationReliability.summarize_outcomes(
        outcomes
    )

    assert result["wins"] == 3
    assert result["losses"] == 2
    assert result["ties"] == 1
    assert result["paired_observations"] == 6
    assert result["win_rate"] == 60.0


def test_summarize_outcomes_handles_all_wins():
    result = RecommendationReliability.summarize_outcomes(
        ["win", "win", "win"]
    )

    assert result["wins"] == 3
    assert result["losses"] == 0
    assert result["ties"] == 0
    assert result["win_rate"] == 100.0


def test_summarize_outcomes_handles_all_losses():
    result = RecommendationReliability.summarize_outcomes(
        ["loss", "loss"]
    )

    assert result["wins"] == 0
    assert result["losses"] == 2
    assert result["win_rate"] == 0.0


def test_summarize_outcomes_returns_none_when_all_ties():
    result = RecommendationReliability.summarize_outcomes(
        ["tie", "tie", "tie"]
    )

    assert result["wins"] == 0
    assert result["losses"] == 0
    assert result["ties"] == 3
    assert result["win_rate"] is None


def test_summarize_outcomes_handles_empty_list():
    result = RecommendationReliability.summarize_outcomes([])

    assert result == {
        "wins": 0,
        "losses": 0,
        "ties": 0,
        "paired_observations": 0,
        "win_rate": None,
    }


# ---------------------------------------------------------
# STABILITY TESTS
# ---------------------------------------------------------

def test_calculate_stability_returns_none_for_empty_values():
    assert (
        RecommendationReliability.calculate_stability([])
        is None
    )


def test_calculate_stability_handles_single_value():
    result = RecommendationReliability.calculate_stability(
        [0.5]
    )

    assert result["count"] == 1
    assert result["mean"] == 0.5
    assert result["median"] == 0.5
    assert result["std_dev"] == 0.0
    assert result["min"] == 0.5
    assert result["max"] == 0.5
    assert result["coefficient_of_variation"] is None


def test_calculate_stability_calculates_multiple_values():
    result = RecommendationReliability.calculate_stability(
        [1, 2, 3, 4, 5]
    )

    assert result["count"] == 5
    assert result["mean"] == 3.0
    assert result["median"] == 3.0
    assert result["std_dev"] == 1.5811
    assert result["min"] == 1
    assert result["max"] == 5
    assert result["coefficient_of_variation"] == 52.7


def test_calculate_stability_handles_zero_average():
    result = RecommendationReliability.calculate_stability(
        [-1, 1]
    )

    assert result["mean"] == 0.0
    assert result["coefficient_of_variation"] is None


def test_calculate_stability_handles_negative_average():
    result = RecommendationReliability.calculate_stability(
        [-4, -2]
    )

    assert result["mean"] == -3.0
    assert result["coefficient_of_variation"] == 47.14


# ---------------------------------------------------------
# ANALYZE TESTS
# ---------------------------------------------------------

def test_analyze_raises_when_baseline_is_missing():
    comparisons = [
        make_comparison(
            "bulbul:v4-flash",
            [make_result()],
        )
    ]

    with pytest.raises(
        ValueError,
        match="Baseline model not found",
    ):
        RecommendationReliability.analyze(comparisons)


def test_analyze_returns_empty_when_only_baseline_exists():
    comparisons = [
        make_comparison(
            "bulbul:v4-pro",
            [make_result()],
        )
    ]

    result = RecommendationReliability.analyze(comparisons)

    assert result == []


def test_analyze_returns_empty_when_no_comparisons_exist():
    with pytest.raises(
        ValueError,
        match="Baseline model not found",
    ):
        RecommendationReliability.analyze([])


def test_analyze_ignores_failed_results():
    baseline = [
        make_result(status="failed")
    ]

    candidate = [
        make_result(status="failed")
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    result = RecommendationReliability.analyze(comparisons)

    assert result == []


def test_analyze_generates_complete_language_report():
    comparisons = make_paired_comparisons(count=1)

    reports = RecommendationReliability.analyze(comparisons)

    assert len(reports) == 1

    report = reports[0]

    assert report["baseline_model"] == "bulbul:v4-pro"
    assert report["candidate_model"] == "bulbul:v4-flash"
    assert report["language_code"] == "hi-IN"
    assert report["evidence_level"] == "low"
    assert report["paired_test_count"] == 1

    assert "wer" in report["metrics"]
    assert "cer" in report["metrics"]
    assert "tts_latency" in report["metrics"]
    assert "asr_latency" in report["metrics"]

    assert "wer" in report["candidate_stability"]
    assert "cer" in report["candidate_stability"]
    assert "tts_latency" in report["candidate_stability"]
    assert "asr_latency" in report["candidate_stability"]


def test_analyze_calculates_win_loss_and_tie():
    baseline = [
        make_result(
            test_id="test_001",
            wer=2.0,
            cer=1.0,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
        make_result(
            test_id="test_002",
            wer=2.0,
            cer=1.0,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
        make_result(
            test_id="test_003",
            wer=2.0,
            cer=1.0,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
    ]

    candidate = [
        make_result(
            test_id="test_001",
            wer=1.0,
            cer=0.5,
            tts_latency=0.3,
            asr_latency=0.2,
        ),
        make_result(
            test_id="test_002",
            wer=3.0,
            cer=2.0,
            tts_latency=0.7,
            asr_latency=0.4,
        ),
        make_result(
            test_id="test_003",
            wer=2.0,
            cer=1.0,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["wins"] == 1
    assert wer["losses"] == 1
    assert wer["ties"] == 1
    assert wer["paired_observations"] == 3
    assert wer["win_rate"] == 50.0


def test_analyze_calculates_mean_difference():
    baseline = [
        make_result(test_id="test_001", wer=2.0),
        make_result(test_id="test_002", wer=4.0),
    ]

    candidate = [
        make_result(test_id="test_001", wer=1.0),
        make_result(test_id="test_002", wer=3.0),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["mean_baseline"] == 3.0
    assert wer["mean_candidate"] == 2.0
    assert wer["mean_difference"] == -1.0


def test_analyze_ignores_unmatched_observations():
    baseline = [
        make_result(test_id="test_001"),
        make_result(test_id="test_002"),
    ]

    candidate = [
        make_result(test_id="test_001"),
        make_result(test_id="test_003"),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    assert reports[0]["paired_test_count"] == 1


def test_analyze_matches_repetitions_separately():
    baseline = [
        make_result(test_id="test_001", repetition=1),
        make_result(test_id="test_001", repetition=2),
    ]

    candidate = [
        make_result(test_id="test_001", repetition=1),
        make_result(test_id="test_001", repetition=3),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    assert reports[0]["paired_test_count"] == 1


def test_analyze_skips_metrics_missing_from_either_model():
    baseline = [
        make_result(
            test_id="test_001",
            wer=None,
            cer=1.0,
            tts_latency=None,
            asr_latency=0.3,
        )
    ]

    candidate = [
        make_result(
            test_id="test_001",
            wer=2.0,
            cer=None,
            tts_latency=0.5,
            asr_latency=None,
        )
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    # No metric has valid paired observations.
    assert reports == []

@pytest.mark.parametrize(
    "count,expected",
    [
        (9, "low"),
        (10, "moderate"),
        (29, "moderate"),
        (30, "larger_sample"),
    ],
)
def test_analyze_assigns_evidence_levels(count, expected):
    comparisons = make_paired_comparisons(count=count)

    reports = RecommendationReliability.analyze(comparisons)

    assert len(reports) == 1
    assert reports[0]["evidence_level"] == expected
    assert reports[0]["paired_test_count"] == count


# ---------------------------------------------------------
# REPEATABILITY TESTS
# ---------------------------------------------------------

def test_analyze_repeatability_is_100_percent_for_consistent_results():
    baseline = [
        make_result(test_id="test_001", repetition=1, wer=2.0),
        make_result(test_id="test_001", repetition=2, wer=2.0),
        make_result(test_id="test_001", repetition=3, wer=2.0),
    ]

    candidate = [
        make_result(test_id="test_001", repetition=1, wer=1.0),
        make_result(test_id="test_001", repetition=2, wer=1.0),
        make_result(test_id="test_001", repetition=3, wer=1.0),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["repeatability"] == 100.0
    assert wer["repeatability_test_cases"] == 1


def test_analyze_repeatability_is_zero_for_inconsistent_results():
    baseline = [
        make_result(test_id="test_001", repetition=1, wer=2.0),
        make_result(test_id="test_001", repetition=2, wer=2.0),
    ]

    candidate = [
        make_result(test_id="test_001", repetition=1, wer=1.0),
        make_result(test_id="test_001", repetition=2, wer=3.0),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["repeatability"] == 0.0
    assert wer["repeatability_test_cases"] == 1


def test_analyze_repeatability_ignores_ties_when_counting_decisive_results():
    baseline = [
        make_result(test_id="test_001", repetition=1, wer=2.0),
        make_result(test_id="test_001", repetition=2, wer=2.0),
        make_result(test_id="test_001", repetition=3, wer=2.0),
    ]

    candidate = [
        make_result(test_id="test_001", repetition=1, wer=1.0),
        make_result(test_id="test_001", repetition=2, wer=2.0),
        make_result(test_id="test_001", repetition=3, wer=2.0),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["repeatability"] is None
    assert wer["repeatability_test_cases"] == 0


def test_analyze_repeatability_handles_multiple_test_cases():
    baseline = [
        make_result(test_id="test_001", repetition=1, wer=2.0),
        make_result(test_id="test_001", repetition=2, wer=2.0),
        make_result(test_id="test_002", repetition=1, wer=2.0),
        make_result(test_id="test_002", repetition=2, wer=2.0),
    ]

    candidate = [
        make_result(test_id="test_001", repetition=1, wer=1.0),
        make_result(test_id="test_001", repetition=2, wer=1.0),
        make_result(test_id="test_002", repetition=1, wer=3.0),
        make_result(test_id="test_002", repetition=2, wer=3.0),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    wer = reports[0]["metrics"]["wer"]

    assert wer["repeatability"] == 100.0
    assert wer["repeatability_test_cases"] == 2


# ---------------------------------------------------------
# LANGUAGE AND CUSTOM BASELINE TESTS
# ---------------------------------------------------------

def test_analyze_supports_multiple_languages():
    baseline = [
        make_result(
            test_id="hi_001",
            language_code="hi-IN",
        ),
        make_result(
            test_id="ta_001",
            language_code="ta-IN",
        ),
    ]

    candidate = [
        make_result(
            test_id="hi_001",
            language_code="hi-IN",
        ),
        make_result(
            test_id="ta_001",
            language_code="ta-IN",
        ),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(comparisons)

    languages = {
        report["language_code"]
        for report in reports
    }

    assert languages == {"hi-IN", "ta-IN"}


def test_analyze_supports_custom_baseline():
    baseline = [
        make_result()
    ]

    candidate = [
        make_result()
    ]

    comparisons = [
        make_comparison("custom-baseline", baseline),
        make_comparison("bulbul:v4-flash", candidate),
    ]

    reports = RecommendationReliability.analyze(
        comparisons,
        baseline_model="custom-baseline",
    )

    assert len(reports) == 1
    assert reports[0]["baseline_model"] == "custom-baseline"


def test_analyze_skips_candidate_that_is_also_baseline():
    comparisons = [
        make_comparison(
            "bulbul:v4-pro",
            [make_result()],
        )
    ]

    reports = RecommendationReliability.analyze(comparisons)

    assert reports == []
