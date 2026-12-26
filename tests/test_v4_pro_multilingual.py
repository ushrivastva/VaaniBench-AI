
from backend.app.evaluation.comparison_runner import ComparisonRunner
from backend.app.evaluation.dataset_registry import DATASET_REGISTRY
from backend.app.evaluation.leaderboard import Leaderboard


def main():

    print("\n===== VAANIBENCH BULBUL V4 PRO MULTILINGUAL TEST =====")

    # One test case per language for compatibility validation
    dataset = [
        cases[0]
        for cases in DATASET_REGISTRY.values()
        if cases
    ]

    runner = ComparisonRunner()

    comparison_results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=1
    )

    print("\n===== V4 PRO LANGUAGE RESULTS =====")

    for comparison in comparison_results:

        print(f"\nModel: {comparison['model']}")
        print(f"Speaker: {comparison['speaker']}")
        print(f"Status: {comparison['status']}")

        for result in comparison["results"]:
            print(
                f"\nLanguage: {result.get('language_code')}"
                f"\nTest: {result.get('id')}"
                f"\nStatus: {result.get('status')}"
            )

            if result.get("status") == "completed":
                print(f"WER: {result['wer']['wer_percentage']}%")
                print(f"CER: {result['cer']['cer_percentage']}%")
                print(f"TTS: {result['tts_latency_seconds']} seconds")
                print(f"ASR: {result['asr_latency_seconds']} seconds")
            else:
                print(f"Error: {result.get('error')}")

    metrics = [
        ("average_wer", "V4 PRO MULTILINGUAL WER", "average_wer"),
        ("average_cer", "V4 PRO MULTILINGUAL CER", "average_cer"),
        ("tts_median", "V4 PRO MULTILINGUAL TTS", "tts_median"),
        ("asr_median", "V4 PRO MULTILINGUAL ASR", "asr_median"),
    ]

    for metric, title, display_metric in metrics:

        if metric == "average_wer":
            ranking = Leaderboard.rank_by_wer(comparison_results)
        elif metric == "average_cer":
            ranking = Leaderboard.rank_by_cer(comparison_results)
        elif metric == "tts_median":
            ranking = Leaderboard.rank_by_tts_latency(comparison_results)
        else:
            ranking = Leaderboard.rank_by_asr_latency(comparison_results)

        Leaderboard.display_leaderboard(
            ranking,
            title,
            display_metric
        )

    print("\n===== V4 PRO MULTILINGUAL TEST COMPLETED =====")


if __name__ == "__main__":
    main()
