
import json
from pathlib import Path
from collections import defaultdict
from statistics import mean, median

from backend.app.evaluation.recommendation_engine import (
    RecommendationEngine
)


def build_language_reports(comparison_results):

    grouped = defaultdict(list)

    for comparison in comparison_results:

        for result in comparison.get("results", []):

            if result.get("status") != "completed":
                continue

            key = (
                comparison["model"],
                comparison["speaker"],
                result["language_code"]
            )

            grouped[key].append(result)

    language_reports = []

    for (model, speaker, language), results in grouped.items():

        def extract(metric, field):

            values = []

            for result in results:

                data = result.get(metric)

                if not isinstance(data, dict):
                    continue

                value = data.get(field)

                if (
                    isinstance(value, (int, float))
                    and not isinstance(value, bool)
                ):
                    values.append(value)

            return values

        wer = extract("wer", "wer_percentage")
        cer = extract("cer", "cer_percentage")

        tts = [
            r["tts_latency_seconds"]
            for r in results
            if isinstance(r.get("tts_latency_seconds"), (int, float))
            and not isinstance(r.get("tts_latency_seconds"), bool)
        ]

        asr = [
            r["asr_latency_seconds"]
            for r in results
            if isinstance(r.get("asr_latency_seconds"), (int, float))
            and not isinstance(r.get("asr_latency_seconds"), bool)
        ]

        language_reports.append({

            "model": model,
            "speaker": speaker,
            "language_code": language,

            "metrics": {

                "wer": {
                    "mean": mean(wer) if wer else None
                },

                "cer": {
                    "mean": mean(cer) if cer else None
                },

                "tts_latency": {
                    "median": median(tts) if tts else None
                },

                "asr_latency": {
                    "median": median(asr) if asr else None
                }
            },

            "observation_counts": {
                "wer": len(wer),
                "cer": len(cer),
                "tts_latency": len(tts),
                "asr_latency": len(asr)
            }
        })

    return language_reports


def main():

    project_root = Path(__file__).resolve().parents[1]

    benchmark_file = (
        project_root
        / "backend"
        / "storage"
        / "benchmarks"
        / "v4_pro_vs_v4_flash_multilingual_latest.json"
    )

    statistical_file = (
        project_root
        / "backend"
        / "storage"
        / "benchmarks"
        / "statistical_validation_latest.json"
    )

    if not benchmark_file.exists():
        raise FileNotFoundError(benchmark_file)

    if not statistical_file.exists():
        raise FileNotFoundError(statistical_file)

    with benchmark_file.open("r", encoding="utf-8") as file:
        benchmark_payload = json.load(file)

    with statistical_file.open("r", encoding="utf-8") as file:
        statistical_payload = json.load(file)

    comparison_results = benchmark_payload.get(
        "comparison_results", []
    )

    statistical_reports = statistical_payload.get(
        "reports", []
    )

    if not comparison_results:
        raise ValueError("No benchmark comparison results found.")

    if not statistical_reports:
        raise ValueError("No statistical reports found.")

    if statistical_payload.get(
        "multiple_testing_correction"
    ) != "Holm-Bonferroni":
        raise ValueError(
            "Expected Holm-Bonferroni statistical report."
        )

    language_reports = build_language_reports(
        comparison_results
    )

    languages = ["hi-IN", "ta-IN", "bn-IN", "en-IN"]

    recommendations = []

    print("\n===== VAANIBENCH EVIDENCE-AWARE RECOMMENDATIONS =====")
    print(f"Benchmark: {benchmark_file.name}")
    print(f"Statistical report: {statistical_file.name}")

    for language in languages:

        result = RecommendationEngine.recommend(
            language_reports=language_reports,
            language_code=language,
            statistical_reports=statistical_reports,
            alpha=statistical_payload.get("alpha", 0.05)
        )

        recommendations.append(result)

        print(f"\n{'=' * 55}")
        print(f"Language: {language}")

        if result["status"] != "success":
            print(f"Status: {result['status']}")
        else:
            winner = result["performance_winner"]

            print(
                f"Performance winner: {winner['model']}"
            )

            print(
                f"Performance score: {winner['score']}"
            )

        print("\nPerformance ranking:")

        for rank, item in enumerate(
            result.get("ranking", []),
            start=1
        ):

            print(
                f"{rank}. {item['model']} | "
                f"Score: {item['score']}"
            )

        print("\nStatistical evidence:")

        for metric, evidence in result.get(
            "statistical_evidence", {}
        ).items():

            print(
                f"{metric}: "
                f"{evidence['status']} | "
                f"Direction: {evidence['direction']} | "
                f"Adjusted p: {evidence['adjusted_p_value']}"
            )

            ci = evidence["confidence_interval"]

            print(
                f"  95% CI: "
                f"[{ci['lower']}, {ci['upper']}]"
            )

            print(
                f"  Effect size: "
                f"{evidence['effect_size']}"
            )

        summary = result.get("statistical_summary", {})

        print(
            "\nSignificant comparisons: "
            f"{summary.get('significant_count', 0)}/"
            f"{summary.get('metrics_tested', 0)}"
        )

        print("\nMetric advantages:")

        for reason in result.get("reasons", []):

            print(
                f"{reason['metric']}: "
                f"{', '.join(reason['best_models'])} "
                f"(best value: {reason['best_value']})"
            )

        print("\nObservation counts:")

        for report in language_reports:

            if report["language_code"] == language:

                print(
                    f"{report['model']}: "
                    f"{report['observation_counts']}"
                )

    output_file = (
        project_root
        / "backend"
        / "storage"
        / "benchmarks"
        / "recommendations_latest.json"
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    output_payload = {

        "experiment": benchmark_payload.get("experiment"),

        "benchmark_source": benchmark_file.name,

        "statistical_source": statistical_file.name,

        "multiple_testing_correction": (
            statistical_payload.get(
                "multiple_testing_correction"
            )
        ),

        "recommendations": recommendations
    }

    with output_file.open("w", encoding="utf-8") as file:

        json.dump(
            output_payload,
            file,
            ensure_ascii=False,
            indent=2,
            allow_nan=False
        )

    print(f"\nRecommendations saved: {output_file}")


if __name__ == "__main__":
    main()
