
from datetime import datetime, timezone

from backend.app.evaluation.comparison_runner import (
    ComparisonRunner
)

from backend.app.evaluation.benchmark_result_store import (
    BenchmarkResultStore
)

from backend.app.evaluation.dataset_registry import (
    get_all_datasets
)


MODELS = [
    "bulbul:v4-pro",
    "bulbul:v4-flash"
]

SPEAKER = "shubh_enhi_ads"
REPETITIONS = 3

EXPERIMENT_NAME = (
    "v4_pro_vs_v4_flash_multilingual"
)


def main():

    dataset = get_all_datasets()

    languages = sorted({
        item["language_code"]
        for item in dataset
    })

    print("\n===== VAANIBENCH FULL COMPARISON =====")
    print(f"Dataset cases: {len(dataset)}")
    print(f"Languages: {languages}")
    print(f"Models: {MODELS}")
    print(f"Speaker: {SPEAKER}")
    print(f"Repetitions: {REPETITIONS}")

    expected_generations = (
        len(dataset) * len(MODELS) * REPETITIONS
    )

    print(
        f"Expected audio generations: "
        f"{expected_generations}"
    )

    confirmation = input(
        "\nType START to launch the full benchmark: "
    ).strip()

    if confirmation != "START":
        print("Benchmark cancelled.")
        return

    started_at = datetime.now(
        timezone.utc
    ).isoformat()

    runner = ComparisonRunner()

    comparison_results = runner.run(
        dataset=dataset,
        models=MODELS,
        repetitions=REPETITIONS
    )

    completed_at = datetime.now(
        timezone.utc
    ).isoformat()

    metadata = {
        "started_at": started_at,
        "completed_at": completed_at,
        "models": MODELS,
        "speaker": SPEAKER,
        "languages": languages,
        "dataset_cases": len(dataset),
        "repetitions": REPETITIONS,
        "expected_generations": expected_generations,
        "benchmark_version": "1.0"
    }

    store = BenchmarkResultStore()

    saved = store.save_results(
        comparison_results=comparison_results,
        experiment_name=EXPERIMENT_NAME,
        metadata=metadata
    )

    print("\n===== BENCHMARK FINISHED =====")

    for comparison in comparison_results:
        print(
            comparison["model"],
            comparison["status"],
            comparison["successful_tests"],
            "/",
            comparison["expected_tests"]
        )

    print("\nLatest report:")
    print(saved["latest_path"])


if __name__ == "__main__":
    main()
