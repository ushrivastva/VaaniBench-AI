
from backend.app.evaluation.comparison_runner import ComparisonRunner
from backend.app.evaluation.comparison_registry import MODEL_REGISTRY
from backend.app.evaluation.test_dataset import HINDI_TEST_DATASET
from backend.app.evaluation.leaderboard import Leaderboard


def main():

    print("\n===== VAANIBENCH REAL MODEL COMPARISON =====")

    print("\nModels:")
    for model in MODEL_REGISTRY:
        print(f"- {model}")

    # One Hindi test case for the initial smoke test
    dataset = HINDI_TEST_DATASET[:1]

    runner = ComparisonRunner()

    comparison_results = runner.run(
        dataset=dataset,
        models=list(MODEL_REGISTRY.keys()),
        repetitions=1
    )

    print("\n===== COMPARISON SUMMARY =====")

    for result in comparison_results:
        print(
            f"\nModel: {result['model']}"
            f"\nSpeaker: {result['speaker']}"
            f"\nStatus: {result['status']}"
            f"\nSuccessful: {result['successful_tests']}"
            f"\nFailed: {result['failed_tests']}"
        )

    print("\n===== REAL HINDI WER LEADERBOARD =====")

    wer_ranking = Leaderboard.rank_by_wer(
        comparison_results,
        language_code="hi-IN"
    )

    Leaderboard.display_leaderboard(
        wer_ranking,
        "HINDI WER LEADERBOARD",
        "average_wer"
    )

    print("\n===== REAL HINDI TTS LEADERBOARD =====")

    tts_ranking = Leaderboard.rank_by_tts_latency(
        comparison_results,
        language_code="hi-IN"
    )

    Leaderboard.display_leaderboard(
        tts_ranking,
        "HINDI TTS LEADERBOARD",
        "tts_median"
    )

    print("\n===== REAL HINDI CER LEADERBOARD =====")

    cer_ranking = Leaderboard.rank_by_cer(
        comparison_results,
        language_code="hi-IN"
    )

    Leaderboard.display_leaderboard(
        cer_ranking,
        "HINDI CER LEADERBOARD",
        "average_cer"
    )

    print("\n===== REAL HINDI ASR LEADERBOARD =====")

    asr_ranking = Leaderboard.rank_by_asr_latency(
        comparison_results,
        language_code="hi-IN"
    )

    Leaderboard.display_leaderboard(
        asr_ranking,
        "HINDI ASR LEADERBOARD",
        "asr_median"
    )

    print("\n===== REAL COMPARISON COMPLETED =====")


if __name__ == "__main__":
    main()
