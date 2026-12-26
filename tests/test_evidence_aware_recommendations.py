
import pytest

from backend.app.evaluation.recommendation_engine import (
    RecommendationEngine
)


MODELS = [
    {
        "model": "bulbul:v4-pro",
        "speaker": "shubh_enhi_ads",
        "language_code": "hi-IN",
        "metrics": {
            "wer": {"mean": 1.15},
            "cer": {"mean": 0.46},
            "tts_latency": {"median": 0.73},
            "asr_latency": {"median": 0.34}
        }
    },
    {
        "model": "bulbul:v4-flash",
        "speaker": "shubh_enhi_ads",
        "language_code": "hi-IN",
        "metrics": {
            "wer": {"mean": 1.35},
            "cer": {"mean": 0.46},
            "tts_latency": {"median": 0.50},
            "asr_latency": {"median": 0.32}
        }
    }
]


def make_statistical_report(
    metric,
    mean_difference,
    adjusted_p,
    lower,
    upper,
    effect_size,
    significant
):

    return {
        "language_code": "hi-IN",
        "baseline_model": "bulbul:v4-pro",
        "candidate_model": "bulbul:v4-flash",
        "metric": metric,
        "results": {
            "mean_difference": mean_difference,
            "sentence_weighted_mean_difference": mean_difference,
            "paired_observations": 150,
            "unique_sentences": 50,
            "wilcoxon": {
                "raw_p_value": adjusted_p,
                "adjusted_p_value": adjusted_p,
                "significant_after_correction": significant
            },
            "bootstrap": {
                "confidence_level": 0.95,
                "lower": lower,
                "upper": upper
            },
            "effect_size": {
                "matched_pairs_rank_biserial": effect_size,
                "interpretation": (
                    "negative favors candidate"
                    if effect_size < 0
                    else "positive favors baseline"
                    if effect_size > 0
                    else "no_observed_difference"
                )
            }
        }
    }


@pytest.fixture
def statistical_reports():

    return [
        make_statistical_report(
            "wer", 0.19, 1.0,
            0.0, 0.57, 1.0, False
        ),
        make_statistical_report(
            "cer", 0.0, 1.0,
            0.0, 0.0, 0.0, False
        ),
        make_statistical_report(
            "tts_latency", -0.23, 0.000001,
            -0.25, -0.21, -1.0, True
        ),
        make_statistical_report(
            "asr_latency", -0.02, 0.54,
            -0.04, -0.001, -0.30, False
        )
    ]


@pytest.fixture
def recommendation(statistical_reports):

    return RecommendationEngine.recommend(
        language_reports=MODELS,
        language_code="hi-IN",
        statistical_reports=statistical_reports
    )


def test_pro_wins_weighted_performance(recommendation):

    assert recommendation["status"] == "success"

    assert (
        recommendation["performance_winner"]["model"]
        == "bulbul:v4-pro"
    )

    assert recommendation["performance_winner"]["score"] == 70.0


def test_flash_tts_advantage_is_significant(recommendation):

    evidence = recommendation["statistical_evidence"]

    tts = evidence["tts_latency"]

    assert tts["significant_after_correction"] is True

    assert tts["direction"] == "favors_candidate"

    assert tts["adjusted_p_value"] < 0.05


def test_accuracy_advantage_is_not_claimed_significant(
    recommendation
):

    evidence = recommendation["statistical_evidence"]

    assert (
        evidence["wer"]["significant_after_correction"]
        is False
    )

    assert (
        evidence["cer"]["significant_after_correction"]
        is False
    )


def test_tied_cer_has_no_observed_direction(recommendation):

    cer = recommendation["statistical_evidence"]["cer"]

    assert cer["direction"] == "no_observed_direction"

    assert cer["effect_size"] == 0.0


def test_confidence_intervals_are_preserved(recommendation):

    tts = recommendation["statistical_evidence"]["tts_latency"]

    assert tts["confidence_interval"]["lower"] == -0.25

    assert tts["confidence_interval"]["upper"] == -0.21


def test_statistical_summary_counts_significant_metrics(
    recommendation
):

    summary = recommendation["statistical_summary"]

    assert summary["metrics_tested"] == 4

    assert summary["significant_count"] == 1

    assert summary["significant_metrics"] == [
        "tts_latency"
    ]


def test_invalid_negative_weight_is_rejected():

    with pytest.raises(ValueError):

        RecommendationEngine.recommend(
            language_reports=MODELS,
            language_code="hi-IN",
            weights={
                "wer": -0.4,
                "cer": 0.3,
                "tts_latency": 0.2,
                "asr_latency": 0.1
            }
        )


def test_unknown_metric_is_rejected():

    with pytest.raises(ValueError):

        RecommendationEngine.recommend(
            language_reports=MODELS,
            language_code="hi-IN",
            weights={
                "unknown_metric": 1.0
            }
        )


def test_missing_language_returns_no_data():

    result = RecommendationEngine.recommend(
        language_reports=MODELS,
        language_code="ta-IN"
    )

    assert result["status"] == "no_data"

    assert result["recommendation"] is None
