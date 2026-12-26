
from backend.app.evaluation.comparison_runner import ComparisonRunner
from backend.app.evaluation.dataset_registry import get_all_datasets
from backend.app.evaluation.leaderboard import Leaderboard
from backend.app.evaluation.benchmark_result_store import (
    BenchmarkResultStore
    )

def main():

    print("\n===== VAANIBENCH V4 PRO FULL BENCHMARK =====")

    dataset = get_all_datasets()

    print(f"Total test cases: {len(dataset)}")
    print("Model: bulbul:v4-pro")
    print("Speaker: shubh_enhi_ads")
    print("Repetitions: 3")

    runner = ComparisonRunner()

    comparison_results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=3
    )

    store = BenchmarkResultStore()

    store.save_results(
        comparison_results,
        experiment_name="bulbul_v4_pro_multilingual"
    )

    print("\n===== BENCHMARK SUMMARY =====")

    for comparison in comparison_results:
        print(f"Model: {comparison['model']}")
        print(f"Status: {comparison['status']}")
        print(f"Successful runs: {comparison['successful_tests']}")
        print(f"Failed runs: {comparison['failed_tests']}")

    languages = ["hi-IN", "ta-IN", "bn-IN", "en-IN"]

    rankings = [
        ("WER", Leaderboard.rank_by_wer, "average_wer"),
        ("CER", Leaderboard.rank_by_cer, "average_cer"),
        ("TTS LATENCY", Leaderboard.rank_by_tts_latency, "tts_median"),
        ("ASR LATENCY", Leaderboard.rank_by_asr_latency, "asr_median"),
    ]

    for language in languages:

        print(f"\n\n========== {language} RESULTS ==========")

        for title, rank_function, metric in rankings:

            ranking = rank_function(
                comparison_results,
                language_code=language
            )

            Leaderboard.display_leaderboard(
                ranking,
                f"{language} {title}",
                metric
            )

    print("\n===== V4 PRO FULL BENCHMARK COMPLETED =====")


if __name__ == "__main__":
    main()

