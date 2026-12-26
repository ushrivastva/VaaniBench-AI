import json
from pathlib import Path
from datetime import datetime

from backend.app.evaluation.comparison_runner import ComparisonRunner
from backend.app.evaluation.comparison_registry import MODEL_REGISTRY
from backend.app.evaluation.dataset_registry import get_all_datasets
from backend.app.evaluation.leaderboard import Leaderboard


def main():
    print("\n===== VAANIBENCH V4 MODEL COMPARISON =====")

    dataset = get_all_datasets()
    models = ["bulbul:v4-pro", "bulbul:v4-flash"]
    speaker = "shubh_enhi_ads"
    repetitions = 3

    # Restrict both models to the same speaker for a fair comparison.
    original_speakers = {
        model: MODEL_REGISTRY[model]["speakers"].copy()
        for model in models
    }

    try:
        for model in models:
            MODEL_REGISTRY[model]["speakers"] = [speaker]

        runner = ComparisonRunner()

        comparison_results = runner.run(
            dataset=dataset,
            models=models,
            repetitions=repetitions
        )

    finally:
        # Restore the original registry.
        for model, speakers in original_speakers.items():
            MODEL_REGISTRY[model]["speakers"] = speakers

    # Save raw results.
    project_root = Path(__file__).resolve().parents[1]
    benchmark_dir = (
        project_root
        / "backend"
        / "storage"
        / "benchmarks"
    )
    benchmark_dir.mkdir(parents=True, exist_ok=True)

    output_file = (
        benchmark_dir
        / "v4_pro_vs_v4_flash_multilingual_latest.json"
    )

    payload = {
        "experiment": "v4_pro_vs_v4_flash_multilingual",
        "models": models,
        "speaker": speaker,
        "languages": ["hi-IN", "ta-IN", "bn-IN", "en-IN"],
        "dataset_cases": len(dataset),
        "repetitions": repetitions,
        "observations": sum(
            len(item.get("results", []))
            for item in comparison_results
        ),
        "created_at": datetime.now().astimezone().isoformat(),
        "comparison_results": comparison_results
    }

    with output_file.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)

    print(f"\nResults saved: {output_file}")

    # Display language-specific rankings.
    rankings = [
        ("WER", Leaderboard.rank_by_wer, "average_wer"),
        ("CER", Leaderboard.rank_by_cer, "average_cer"),
        ("TTS LATENCY", Leaderboard.rank_by_tts_latency, "tts_median"),
        ("ASR LATENCY", Leaderboard.rank_by_asr_latency, "asr_median"),
    ]

    for language in ["hi-IN", "ta-IN", "bn-IN", "en-IN"]:
        for title, rank_function, metric in rankings:
            results = rank_function(
                comparison_results,
                language_code=language
            )
            Leaderboard.display_leaderboard(
                results,
                f"{language} {title}",
                metric
            )

    print("\n===== COMPARISON COMPLETED =====")


if __name__ == "__main__":
    main()