import math
import pytest

from backend.app.evaluation.statistical_validation import (
    StatisticalValidation
)

from backend.app.evaluation.multiple_testing import (
    holm_bonferroni
)

def test_build_pairs_ignores_unregistered_models():
    comparisons = [
        {
            "model": "some-other-model",
            "speaker": "speaker_1",
            "results": [
                {
                    "id": "s1",
                    "repetition": 1,
                    "status": "completed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": 1.0
                }
            ]
        }
    ]

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    assert pairs == []

def make_pair(test_id, baseline=1.0, candidate=2.0, repetition=1):
    return {
        "test_id": test_id,
        "repetition": repetition,
        "speaker": "speaker_1",
        "baseline": baseline,
        "candidate": candidate,
        "difference": candidate - baseline
    }


# --------------------------------------------------
# Metric extraction
# --------------------------------------------------

@pytest.mark.parametrize("value", [True, False, None, "1.5", float("nan"), float("inf")])
def test_extract_metric_rejects_invalid_values(value):
    result = {"tts_latency_seconds": value}
    assert StatisticalValidation.extract_metric(
        result, "tts_latency"
    ) is None


def test_extract_metric_accepts_valid_latency():
    result = {"tts_latency_seconds": 1.25}
    assert StatisticalValidation.extract_metric(
        result, "tts_latency"
    ) == 1.25


def test_extract_metric_accepts_valid_wer():
    result = {"wer": {"wer_percentage": 2.5}}
    assert StatisticalValidation.extract_metric(
        result, "wer"
    ) == 2.5


def test_extract_metric_rejects_invalid_wer_structure():
    assert StatisticalValidation.extract_metric(
        {"wer": 2.5}, "wer"
    ) is None


def test_extract_metric_rejects_missing_wer_value():
    assert StatisticalValidation.extract_metric(
        {"wer": {}}, "wer"
    ) is None


# --------------------------------------------------
# Pair construction
# --------------------------------------------------

def test_build_pairs_ignores_unmatched_and_invalid_records():
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "speaker": "speaker_1",
            "results": [
                {
                    "id": "s1",
                    "repetition": 1,
                    "status": "failed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": 1.0
                },
                {
                    "id": "s2",
                    "repetition": 1,
                    "status": "completed",
                    "language_code": "ta-IN",
                    "tts_latency_seconds": 1.0
                },
                {
                    "id": "s3",
                    "repetition": None,
                    "status": "completed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": 1.0
                },
                {
                    "id": "s4",
                    "repetition": 1,
                    "status": "completed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": None
                }
            ]
        }
    ]

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    assert pairs == []


def test_build_pairs_uses_result_speaker_and_computes_difference():
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "speaker": "default_speaker",
            "results": [{
                "id": "s1",
                "repetition": 1,
                "speaker": "speaker_a",
                "status": "completed",
                "language_code": "hi-IN",
                "tts_latency_seconds": 1.0
            }]
        },
        {
            "model": "bulbul:v4-flash",
            "speaker": "default_speaker",
            "results": [{
                "id": "s1",
                "repetition": 1,
                "speaker": "speaker_a",
                "status": "completed",
                "language_code": "hi-IN",
                "tts_latency_seconds": 0.5
            }]
        }
    ]

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    assert len(pairs) == 1
    assert pairs[0]["speaker"] == "speaker_a"
    assert pairs[0]["difference"] == -0.5


def test_build_pairs_raises_on_duplicate_observation():
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "results": [
                {
                    "id": "s1",
                    "repetition": 1,
                    "status": "completed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": 1.0
                },
                {
                    "id": "s1",
                    "repetition": 1,
                    "status": "completed",
                    "language_code": "hi-IN",
                    "tts_latency_seconds": 1.1
                }
            ]
        }
    ]

    with pytest.raises(ValueError, match="Duplicate observation"):
        StatisticalValidation.build_pairs(
            comparisons,
            "bulbul:v4-pro",
            "bulbul:v4-flash",
            "hi-IN",
            "tts_latency"
        )


# --------------------------------------------------
# Sentence aggregation
# --------------------------------------------------

def test_sentence_differences_average_repetitions():
    pairs = [
        make_pair("s1", 1.0, 2.0, 1),
        make_pair("s1", 1.0, 4.0, 2),
        make_pair("s2", 1.0, 3.0, 1)
    ]

    differences = StatisticalValidation.get_sentence_differences(
        pairs
    )

    assert differences["s1"] == 2.0
    assert differences["s2"] == 2.0


# --------------------------------------------------
# Bootstrap edge cases
# --------------------------------------------------

@pytest.mark.parametrize("iterations", [0, -1])
def test_bootstrap_rejects_invalid_iterations(iterations):
    with pytest.raises(ValueError, match="iterations must be positive"):
        StatisticalValidation.cluster_bootstrap(
            [make_pair("s1")],
            iterations=iterations
        )


@pytest.mark.parametrize("confidence", [0, 1, -0.1, 1.1])
def test_bootstrap_rejects_invalid_confidence(confidence):
    with pytest.raises(ValueError, match="confidence_level"):
        StatisticalValidation.cluster_bootstrap(
            [make_pair("s1")],
            confidence_level=confidence
        )


def test_bootstrap_returns_none_with_one_sentence():
    result = StatisticalValidation.cluster_bootstrap(
        [make_pair("s1")],
        iterations=100
    )

    assert result is None


def test_bootstrap_is_reproducible():
    pairs = [
        make_pair("s1", 1, 2),
        make_pair("s2", 1, 3),
        make_pair("s3", 1, 4)
    ]

    first = StatisticalValidation.cluster_bootstrap(
        pairs, iterations=100, seed=42
    )
    second = StatisticalValidation.cluster_bootstrap(
        pairs, iterations=100, seed=42
    )

    assert first == second


# --------------------------------------------------
# Effect-size edge cases
# --------------------------------------------------

def test_effect_size_all_zero():
    result = StatisticalValidation.calculate_effect_size(
        [0, 0, 0]
    )

    assert result["nonzero_pairs"] == 0
    assert result["matched_pairs_rank_biserial"] == 0.0
    assert result["interpretation"] == "no_observed_difference"


def test_effect_size_negative_direction():
    result = StatisticalValidation.calculate_effect_size(
        [-1, -2, -3]
    )

    assert result["matched_pairs_rank_biserial"] == -1.0
    assert result["interpretation"] == "negative favors candidate"


def test_effect_size_rejects_nonfinite_values():
    with pytest.raises(ValueError, match="non-finite"):
        StatisticalValidation.calculate_effect_size(
            [1, float("nan")]
        )


# --------------------------------------------------
# Metric validation edge cases
# --------------------------------------------------

def test_validate_metric_empty_pairs():
    result = StatisticalValidation.validate_metric([])

    assert result["status"] == "insufficient_data"
    assert result["paired_observations"] == 0


def test_validate_metric_single_sentence():
    result = StatisticalValidation.validate_metric(
        [
            make_pair("s1", 1, 2),
            make_pair("s1", 1, 3, 2)
        ],
        iterations=100
    )

    assert result["status"] == "success"
    assert result["unique_sentences"] == 1
    assert result["wilcoxon"]["status"] == "insufficient_sentence_clusters"
    assert result["wilcoxon"]["raw_p_value"] is None
    assert result["bootstrap"] is None


def test_validate_metric_all_sentence_differences_zero():
    result = StatisticalValidation.validate_metric(
        [
            make_pair("s1", 1, 1),
            make_pair("s2", 2, 2)
        ],
        iterations=100
    )

    assert result["wilcoxon"]["status"] == "all_sentence_differences_zero"
    assert result["wilcoxon"]["raw_p_value"] == 1.0
    assert result["wilcoxon"]["significant"] is False


def test_validate_metric_rejects_nonfinite_values():
    pairs = [
        make_pair("s1", 1, 2),
        make_pair("s2", 1, float("inf"))
    ]

    with pytest.raises(ValueError, match="non-finite"):
        StatisticalValidation.validate_metric(pairs)


def test_validate_metric_handles_wilcoxon_value_error(monkeypatch):
    def raise_error(*args, **kwargs):
        raise ValueError("simulated Wilcoxon failure")

    monkeypatch.setattr(
        "backend.app.evaluation.statistical_validation.wilcoxon",
        raise_error
    )

    result = StatisticalValidation.validate_metric(
        [
            make_pair("s1", 1, 2),
            make_pair("s2", 1, 3)
        ],
        iterations=100
    )

    assert result["wilcoxon"]["status"] == "simulated Wilcoxon failure"
    assert result["wilcoxon"]["raw_p_value"] is None


# --------------------------------------------------
# Analysis behavior
# --------------------------------------------------

def test_analyze_empty_languages_returns_empty_list():
    result = StatisticalValidation.analyze(
        [],
        languages=[]
    )

    assert result == []


def test_analyze_custom_language_and_iterations():
    result = StatisticalValidation.analyze(
        [],
        languages=["hi-IN"],
        iterations=100
    )

    assert len(result) == 4
    assert all(item["language_code"] == "hi-IN" for item in result)


def test_analyze_default_languages():
    result = StatisticalValidation.analyze(
        [],
        iterations=100
    )

    assert len(result) == 16

def create_comparison_data():
    comparisons = []

    for model, offset in [
        ("bulbul:v4-pro", 0.0),
        ("bulbul:v4-flash", -0.2)
    ]:

        results = []

        for sentence in range(50):
            for repetition in range(1, 4):

                results.append({
                    "id": f"hi_{sentence:03d}",
                    "language_code": "hi-IN",
                    "repetition": repetition,
                    "status": "completed",

                    "wer": {
                        "wer_percentage": 10.0 + offset
                    },

                    "cer": {
                        "cer_percentage": 5.0 + offset
                    },

                    "tts_latency_seconds": (
                        1.0 + offset
                    ),

                    "asr_latency_seconds": (
                        0.5 + offset
                    )
                })

        comparisons.append({
            "model": model,
            "speaker": "shubh_enhi_ads",
            "status": "success",
            "results": results
        })

    return comparisons


def test_pairing():

    comparisons = create_comparison_data()

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    assert len(pairs) == 150

    assert len({
        pair["test_id"]
        for pair in pairs
    }) == 50


def test_repetition_aggregation():

    comparisons = create_comparison_data()

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    result = StatisticalValidation.validate_metric(
        pairs,
        iterations=1000
    )

    assert result["paired_observations"] == 150
    assert result["unique_sentences"] == 50

    # Flash is 0.2 seconds faster.
    assert result["mean_difference"] == pytest.approx(-0.2)


def test_cluster_bootstrap():

    comparisons = create_comparison_data()

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    result = StatisticalValidation.cluster_bootstrap(
        pairs,
        iterations=1000
    )

    assert result["cluster_count"] == 50
    assert result["resampling_unit"] == "sentence"

    assert result["lower"] == pytest.approx(-0.2)
    assert result["upper"] == pytest.approx(-0.2)


def test_effect_size():

    result = StatisticalValidation.calculate_effect_size(
        [-1, -2, -3, -4]
    )

    assert result["matched_pairs"] == 4
    assert result["matched_pairs_rank_biserial"] == -1.0


def test_holm_bonferroni():

    reports = [
        {
            "results": {
                "wilcoxon": {
                    "p_value": 0.01
                }
            }
        },
        {
            "results": {
                "wilcoxon": {
                    "p_value": 0.03
                }
            }
        },
        {
            "results": {
                "wilcoxon": {
                    "p_value": 0.04
                }
            }
        }
    ]

    corrected = holm_bonferroni(reports)

    p_values = [
        report["results"]["wilcoxon"]["adjusted_p_value"]
        for report in corrected
    ]

    assert p_values == pytest.approx(
        [0.03, 0.06, 0.06]
    )

    assert [
        report["results"]["wilcoxon"][
            "significant_after_correction"
        ]
        for report in corrected
    ] == [True, False, False]


def test_missing_data():

    result = StatisticalValidation.validate_metric(
        [],
        iterations=1000
    )

    assert result["status"] == "insufficient_data"


def test_missing_repetition_does_not_break_pairing():

    comparisons = create_comparison_data()

    # Remove one Flash observation.
    comparisons[1]["results"].pop()

    pairs = StatisticalValidation.build_pairs(
        comparisons,
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "hi-IN",
        "tts_latency"
    )

    assert len(pairs) == 149


def test_multiple_testing_uses_raw_p_value():

    reports = [
        {
            "results": {
                "wilcoxon": {
                    "p_value": 0.02,
                    "raw_p_value": 0.00123456789
                }
            }
        }
    ]

    corrected = holm_bonferroni(reports)

    result = corrected[0]["results"]["wilcoxon"]

    assert result["adjusted_p_value"] == pytest.approx(
        0.00123457
    )




def test_cluster_bootstrap_equal_sentence_weight():
    pairs = [
        {"test_id": "A", "difference": -1.0},
        {"test_id": "A", "difference": -1.0},
        {"test_id": "A", "difference": -1.0},
        {"test_id": "B", "difference": 1.0},
    ]

    sentence_means = (
        StatisticalValidation.get_sentence_differences(pairs)
    )

    # Each sentence contributes exactly once.
    assert sentence_means == {
        "A": -1.0,
        "B": 1.0
    }

    observed_mean = sum(sentence_means.values()) / len(sentence_means)

    assert observed_mean == pytest.approx(0.0)

    result = StatisticalValidation.cluster_bootstrap(
        pairs,
        iterations=1000
    )

    assert result["lower"] <= 0.0
    assert result["upper"] >= 0.0
    assert result["weighting"] == "equal_weight_per_sentence"
    assert result["cluster_count"] == 2
