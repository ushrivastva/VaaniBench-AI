
import pytest

from backend.app.evaluation.comparison_analytics import (
    ComparisonAnalytics,
)


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def make_result(
    result_id="test_001",
    repetition=1,
    language="hi-IN",
    status="completed",
    wer=2.0,
    cer=1.0,
    tts_latency=0.5,
    asr_latency=0.3,
):
    return {
        "id": result_id,
        "repetition": repetition,
        "language_code": language,
        "status": status,
        "wer": {"wer_percentage": wer} if wer is not None else None,
        "cer": {"cer_percentage": cer} if cer is not None else None,
        "tts_latency_seconds": tts_latency,
        "asr_latency_seconds": asr_latency,
    }


def make_comparison(
    model,
    speaker="shubh_enhi_ads",
    results=None,
):
    return {
        "model": model,
        "speaker": speaker,
        "results": results or [],
    }


# --------------------------------------------------
# get_statistics
# --------------------------------------------------

def test_get_statistics_returns_none_for_empty_values():
    assert ComparisonAnalytics.get_statistics([]) is None


def test_get_statistics_calculates_correct_values():
    values = [1, 2, 3, 4, 5]

    result = ComparisonAnalytics.get_statistics(values)

    assert result == {
        "count": 5,
        "mean": 3.0,
        "median": 3,
        "std_dev": 1.5811,
        "min": 1,
        "max": 5,
        "p95": 5,
    }


def test_get_statistics_handles_single_value():
    result = ComparisonAnalytics.get_statistics([4.25])

    assert result == {
        "count": 1,
        "mean": 4.25,
        "median": 4.25,
        "std_dev": 0.0,
        "min": 4.25,
        "max": 4.25,
        "p95": 4.25,
    }


def test_get_statistics_sorts_values_without_mutating_input():
    values = [5, 1, 4, 2, 3]
    original = values.copy()

    result = ComparisonAnalytics.get_statistics(values)

    assert values == original
    assert result["min"] == 1
    assert result["max"] == 5


def test_get_statistics_rounds_results_to_four_decimal_places():
    result = ComparisonAnalytics.get_statistics([
        0.123456,
        0.234567,
        0.345678,
    ])

    assert result["mean"] == 0.2346
    assert result["min"] == 0.1235
    assert result["max"] == 0.3457


def test_get_statistics_calculates_p95_for_large_dataset():
    values = list(range(1, 101))

    result = ComparisonAnalytics.get_statistics(values)

    assert result["count"] == 100
    assert result["p95"] == 95


# --------------------------------------------------
# improvement_percentage
# --------------------------------------------------

@pytest.mark.parametrize(
    "baseline, candidate, expected",
    [
        (100, 80, 20.0),
        (100, 120, -20.0),
        (50, 50, 0.0),
        (10, 7.5, 25.0),
        (200, 0, 100.0),
    ],
)
def test_improvement_percentage(baseline, candidate, expected):
    result = ComparisonAnalytics.improvement_percentage(
        baseline,
        candidate,
    )

    assert result == expected


@pytest.mark.parametrize(
    "baseline, candidate",
    [
        (None, 10),
        (10, None),
        (0, 10),
        (None, None),
    ],
)
def test_improvement_percentage_returns_none_for_invalid_baseline(
    baseline,
    candidate,
):
    result = ComparisonAnalytics.improvement_percentage(
        baseline,
        candidate,
    )

    assert result is None


# --------------------------------------------------
# _extract_metrics
# --------------------------------------------------

def test_extract_metrics_collects_all_supported_metrics():
    results = [
        make_result(
            wer=2.5,
            cer=1.2,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
        make_result(
            result_id="test_002",
            wer=3.5,
            cer=1.8,
            tts_latency=0.7,
            asr_latency=0.4,
        ),
    ]

    metrics = ComparisonAnalytics._extract_metrics(results)

    assert metrics["hi-IN", "wer"] == [2.5, 3.5]
    assert metrics["hi-IN", "cer"] == [1.2, 1.8]
    assert metrics["hi-IN", "tts_latency_seconds"] == [0.5, 0.7]
    assert metrics["hi-IN", "asr_latency_seconds"] == [0.3, 0.4]


def test_extract_metrics_ignores_failed_results():
    results = [
        make_result(
            status="failed",
            wer=10,
            cer=5,
            tts_latency=2,
            asr_latency=1,
        )
    ]

    metrics = ComparisonAnalytics._extract_metrics(results)

    assert len(metrics) == 0


def test_extract_metrics_ignores_results_without_language():
    result = make_result()
    result["language_code"] = None

    metrics = ComparisonAnalytics._extract_metrics([result])

    assert len(metrics) == 0


def test_extract_metrics_handles_missing_metrics():
    result = make_result(
        wer=None,
        cer=None,
        tts_latency=None,
        asr_latency=None,
    )

    metrics = ComparisonAnalytics._extract_metrics([result])

    assert len(metrics) == 0


def test_extract_metrics_preserves_zero_latency():
    result = make_result(
        tts_latency=0,
        asr_latency=0,
    )

    metrics = ComparisonAnalytics._extract_metrics([result])

    assert metrics["hi-IN", "tts_latency_seconds"] == [0]
    assert metrics["hi-IN", "asr_latency_seconds"] == [0]


# --------------------------------------------------
# analyze_by_language
# --------------------------------------------------

def test_analyze_by_language_returns_empty_for_missing_metrics():
    result = make_result(
        wer=None,
        cer=None,
        tts_latency=None,
        asr_latency=None,
    )

    reports = ComparisonAnalytics.analyze_by_language([
        make_comparison("bulbul:v4-pro", results=[result])
    ])

    assert reports == []

def test_analyze_by_language_generates_language_report():
    result = make_result()

    result.update({
        "language_code": "hi-IN",
        "wer": {"wer_percentage": 2.5},
        "cer": {"cer_percentage": 1.2},
        "tts_latency_seconds": 0.5,
        "asr_latency_seconds": 0.3,
    })

    comparisons = [
        make_comparison(
            "bulbul:v4-pro",
            results=[result]
        )
    ]

    reports = ComparisonAnalytics.analyze_by_language(comparisons)

    assert len(reports) == 1

    report = reports[0]

    assert report["model"] == "bulbul:v4-pro"
    assert report["speaker"] == "shubh_enhi_ads"
    assert report["language_code"] == "hi-IN"

    assert report["metrics"]["wer"]["mean"] == 2.5
    assert report["metrics"]["cer"]["mean"] == 1.2
    assert report["metrics"]["tts_latency"]["mean"] == 0.5
    assert report["metrics"]["asr_latency"]["mean"] == 0.3

# --------------------------------------------------
# compare_paired_models
# --------------------------------------------------

def test_compare_paired_models_calculates_model_differences():
    baseline_results = [
        make_result(
            result_id="sentence_001",
            wer=4,
            cer=2,
            tts_latency=0.8,
            asr_latency=0.4,
        ),
        make_result(
            result_id="sentence_002",
            wer=6,
            cer=3,
            tts_latency=1.0,
            asr_latency=0.6,
        ),
    ]

    candidate_results = [
        make_result(
            result_id="sentence_001",
            wer=2,
            cer=1,
            tts_latency=0.4,
            asr_latency=0.2,
        ),
        make_result(
            result_id="sentence_002",
            wer=4,
            cer=2,
            tts_latency=0.5,
            asr_latency=0.3,
        ),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", results=baseline_results),
        make_comparison("bulbul:v4-flash", results=candidate_results),
    ]

    reports = ComparisonAnalytics.compare_paired_models(comparisons)

    assert len(reports) == 1

    report = reports[0]

    assert report["baseline_model"] == "bulbul:v4-pro"
    assert report["candidate_model"] == "bulbul:v4-flash"
    assert report["language_code"] == "hi-IN"

    wer = report["metrics"]["wer"]

    assert wer["baseline_mean"] == 5.0
    assert wer["candidate_mean"] == 3.0
    assert wer["improvement_percentage"] == 40.0
    assert wer["paired_observations"] == 2

    latency = report["metrics"]["tts_latency_seconds"]

    assert latency["baseline_mean"] == 0.9
    assert latency["candidate_mean"] == 0.45
    assert latency["improvement_percentage"] == 50.0
    assert latency["paired_observations"] == 2


def test_compare_paired_models_raises_when_baseline_missing():
    comparisons = [
        make_comparison(
            "bulbul:v4-flash",
            results=[make_result()],
        )
    ]

    with pytest.raises(
        ValueError,
        match="Baseline model not found",
    ):
        ComparisonAnalytics.compare_paired_models(comparisons)


def test_compare_paired_models_ignores_baseline_itself():
    comparisons = [
        make_comparison(
            "bulbul:v4-pro",
            results=[make_result()],
        )
    ]

    reports = ComparisonAnalytics.compare_paired_models(comparisons)

    assert reports == []


def test_compare_paired_models_raises_when_baseline_has_no_completed_results():
    baseline = [
        make_result(status="failed"),
    ]

    candidate = [
        make_result(status="failed"),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ]

    with pytest.raises(
        ValueError,
        match="Baseline model not found",
    ):
        ComparisonAnalytics.compare_paired_models(comparisons)

def test_compare_paired_models_uses_only_matching_observations():
    baseline = [
        make_result(result_id="shared_001"),
        make_result(result_id="baseline_only"),
    ]

    candidate = [
        make_result(result_id="shared_001"),
        make_result(result_id="candidate_only"),
    ]

    comparisons = [
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ]

    reports = ComparisonAnalytics.compare_paired_models(comparisons)

    assert len(reports) == 1

    for metric in reports[0]["metrics"].values():
        assert metric["paired_observations"] == 1


def test_compare_paired_models_matches_repetitions_separately():
    baseline = [
        make_result(result_id="sentence_001", repetition=1, wer=4),
        make_result(result_id="sentence_001", repetition=2, wer=6),
    ]

    candidate = [
        make_result(result_id="sentence_001", repetition=1, wer=2),
        make_result(result_id="sentence_001", repetition=2, wer=3),
    ]

    reports = ComparisonAnalytics.compare_paired_models([
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ])

    assert reports[0]["metrics"]["wer"]["paired_observations"] == 2
    assert reports[0]["metrics"]["wer"]["baseline_mean"] == 5.0
    assert reports[0]["metrics"]["wer"]["candidate_mean"] == 2.5


def test_compare_paired_models_handles_missing_metrics():
    baseline = [
        make_result(
            wer=None,
            cer=None,
            tts_latency=None,
            asr_latency=None,
        )
    ]

    candidate = [
        make_result(
            wer=None,
            cer=None,
            tts_latency=None,
            asr_latency=None,
        )
    ]

    reports = ComparisonAnalytics.compare_paired_models([
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ])

    assert reports == []


def test_compare_paired_models_handles_partially_missing_metrics():
    baseline = [
        make_result(
            wer=4,
            cer=None,
            tts_latency=0.8,
            asr_latency=None,
        )
    ]

    candidate = [
        make_result(
            wer=2,
            cer=None,
            tts_latency=None,
            asr_latency=0.2,
        )
    ]

    reports = ComparisonAnalytics.compare_paired_models([
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ])

    metrics = reports[0]["metrics"]

    assert metrics["wer"]["paired_observations"] == 1
    assert metrics["cer"]["paired_observations"] == 0
    assert metrics["tts_latency_seconds"]["paired_observations"] == 0
    assert metrics["asr_latency_seconds"]["paired_observations"] == 0


def test_compare_paired_models_supports_multiple_languages():
    baseline = [
        make_result(result_id="hi_001", language="hi-IN"),
        make_result(result_id="ta_001", language="ta-IN"),
    ]

    candidate = [
        make_result(result_id="hi_001", language="hi-IN"),
        make_result(result_id="ta_001", language="ta-IN"),
    ]

    reports = ComparisonAnalytics.compare_paired_models([
        make_comparison("bulbul:v4-pro", results=baseline),
        make_comparison("bulbul:v4-flash", results=candidate),
    ])

    languages = [report["language_code"] for report in reports]

    assert languages == ["hi-IN", "ta-IN"]


def test_compare_paired_models_supports_custom_baseline():
    comparisons = [
        make_comparison(
            "custom-baseline",
            results=[make_result(wer=5)],
        ),
        make_comparison(
            "custom-candidate",
            results=[make_result(wer=3)],
        ),
    ]

    reports = ComparisonAnalytics.compare_paired_models(
        comparisons,
        baseline_model="custom-baseline",
    )

    assert reports[0]["baseline_model"] == "custom-baseline"
    assert reports[0]["candidate_model"] == "custom-candidate"
