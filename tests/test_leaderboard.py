
from backend.app.evaluation.leaderboard import Leaderboard


def create_mock_comparison_results():

    return [
        {
            "model": "bulbul:v4-flash",
            "speaker": "ritu_hi_customer",
            "status": "success",
            "results": [
                {
                    "id": "hi_001",
                    "language_code": "hi-IN",
                    "status": "completed",
                    "wer": {"wer_percentage": 5.0},
                    "cer": {"cer_percentage": 1.0},
                    "tts_latency_seconds": 0.55,
                    "asr_latency_seconds": 0.30,
                },
                {
                    "id": "ta_001",
                    "language_code": "ta-IN",
                    "status": "completed",
                    "wer": {"wer_percentage": 8.0},
                    "cer": {"cer_percentage": 2.0},
                    "tts_latency_seconds": 0.70,
                    "asr_latency_seconds": 0.40,
                },
            ],
        },
        {
            "model": "bulbul:v3",
            "speaker": "mani",
            "status": "success",
            "results": [
                {
                    "id": "hi_001",
                    "language_code": "hi-IN",
                    "status": "completed",
                    "wer": {"wer_percentage": 3.0},
                    "cer": {"cer_percentage": 0.5},
                    "tts_latency_seconds": 1.00,
                    "asr_latency_seconds": 0.25,
                },
                {
                    "id": "ta_001",
                    "language_code": "ta-IN",
                    "status": "completed",
                    "wer": {"wer_percentage": 4.0},
                    "cer": {"cer_percentage": 1.0},
                    "tts_latency_seconds": 0.90,
                    "asr_latency_seconds": 0.35,
                },
            ],
        },
    ]


def test_hindi_wer_leaderboard():

    results = create_mock_comparison_results()

    ranking = Leaderboard.rank_by_wer(
        results,
        language_code="hi-IN"
    )

    assert len(ranking) == 2
    assert ranking[0]["model"] == "bulbul:v3"
    assert ranking[0]["average_wer"] == 3.0

    print("\nHindi WER ranking:")
    Leaderboard.display_leaderboard(
        ranking,
        "HINDI WER LEADERBOARD",
        "average_wer"
    )


def test_hindi_tts_leaderboard():

    results = create_mock_comparison_results()

    ranking = Leaderboard.rank_by_tts_latency(
        results,
        language_code="hi-IN"
    )

    assert ranking[0]["model"] == "bulbul:v4-flash"
    assert ranking[0]["tts_median"] == 0.55

    print("\nHindi TTS ranking:")
    Leaderboard.display_leaderboard(
        ranking,
        "HINDI TTS LEADERBOARD",
        "tts_median"
    )


def test_tamil_cer_leaderboard():

    results = create_mock_comparison_results()

    ranking = Leaderboard.rank_by_cer(
        results,
        language_code="ta-IN"
    )

    assert ranking[0]["model"] == "bulbul:v3"
    assert ranking[0]["average_cer"] == 1.0

    print("\nTamil CER ranking:")
    Leaderboard.display_leaderboard(
        ranking,
        "TAMIL CER LEADERBOARD",
        "average_cer"
    )


def test_asr_latency_leaderboard():

    results = create_mock_comparison_results()

    ranking = Leaderboard.rank_by_asr_latency(
        results,
        language_code="hi-IN"
    )

    assert ranking[0]["model"] == "bulbul:v3"
    assert ranking[0]["asr_median"] == 0.25

    print("\nHindi ASR ranking:")
    Leaderboard.display_leaderboard(
        ranking,
        "HINDI ASR LEADERBOARD",
        "asr_median"
    )


def test_multilingual_leaderboard():

    results = create_mock_comparison_results()

    ranking = Leaderboard.rank_by_wer(results)

    assert len(ranking) == 4

    languages = {
        result["language_code"]
        for result in ranking
    }

    assert languages == {"hi-IN", "ta-IN"}

    print("\nMultilingual WER ranking:")

    Leaderboard.display_leaderboard(
        ranking,
        "MULTILINGUAL WER LEADERBOARD",
        "average_wer"
    )


if __name__ == "__main__":

    test_hindi_wer_leaderboard()
    test_hindi_tts_leaderboard()
    test_tamil_cer_leaderboard()
    test_asr_latency_leaderboard()
    test_multilingual_leaderboard()

    print("\nAll leaderboard tests passed!")
