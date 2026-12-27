
import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException

router = APIRouter()

# backend/app/api/dashboard.py -> backend/storage/benchmarks
BACKEND_DIR = Path(__file__).resolve().parents[2]
BENCHMARK_DIR = BACKEND_DIR / "storage" / "benchmarks"

REPORT_FILES = {
    "benchmark": "v4_pro_vs_v4_flash_multilingual_latest.json",
    "statistics": "statistical_validation_latest.json",
    "recommendations": "recommendations_latest.json",
    "analytics": "comparison_analytics_latest.json",
    "language_analytics": "comparison_analytics_by_language_latest.json",
}


def load_report(report_name: str) -> Any:
    """Load and validate a JSON report."""

    filename = REPORT_FILES.get(report_name)

    if filename is None:
        raise ValueError(f"Unknown report: {report_name}")

    path = BENCHMARK_DIR / filename

    if not path.is_file():
        raise HTTPException(
            status_code=503,
            detail=f"Report not found: {filename}",
        )

    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Invalid JSON report: {filename}",
        ) from exc

    except OSError as exc:
        raise HTTPException(
            status_code=503,
            detail=f"Unable to read report: {filename}",
        ) from exc


def get_model_summaries(benchmark: dict) -> list[dict]:
    """Return compact model summaries without individual test records."""

    output = []

    for result in benchmark.get("comparison_results", []):
        output.append({
            "model": result.get("model"),
            "speaker": result.get("speaker"),
            "status": result.get("status"),
            "dataset_size": result.get("dataset_size"),
            "repetitions": result.get("repetitions"),
            "expected_tests": result.get("expected_tests"),
            "actual_tests": result.get("actual_tests"),
            "successful_tests": result.get("successful_tests"),
            "failed_tests": result.get("failed_tests"),
            "summary": result.get("summary", {}),
        })

    return output


@router.get("/overview")
def get_dashboard_overview():
    """Dashboard KPIs and experiment metadata."""

    benchmark = load_report("benchmark")
    statistics = load_report("statistics")

    metadata = benchmark.get("metadata", {})
    summary = benchmark.get("summary", {})
    statistical_summary = statistics.get("summary", {})

    models = get_model_summaries(benchmark)

    return {
        "experiment": benchmark.get("experiment"),
        "created_at": benchmark.get("created_at"),
        "metadata": metadata,
        "summary": summary,
        "models": models,
        "statistics": {
            "total_hypotheses": statistical_summary.get(
                "total_hypotheses", 0
            ),
            "successful_analyses": statistical_summary.get(
                "successful_analyses", 0
            ),
            "significant_after_correction": statistical_summary.get(
                "significant_after_correction", 0
            ),
        },
    }


@router.get("/benchmark")
def get_dashboard_benchmark():
    """Compact benchmark results for model comparison."""

    benchmark = load_report("benchmark")

    return {
        "experiment": benchmark.get("experiment"),
        "created_at": benchmark.get("created_at"),
        "metadata": benchmark.get("metadata", {}),
        "summary": benchmark.get("summary", {}),
        "models": get_model_summaries(benchmark),
    }


@router.get("/languages")
def get_dashboard_languages():
    """Language-wise model comparison."""

    benchmark = load_report("benchmark")

    language_results = []

    for model_result in benchmark.get("comparison_results", []):
        model = model_result.get("model")

        for language_code, language_data in (
            model_result.get("language_summaries", {}).items()
        ):
            language_results.append({
                "model": model,
                "language_code": language_code,
                "successful_tests": language_data.get(
                    "successful_tests", 0
                ),
                "summary": language_data.get("summary", {}),
            })

    return {
        "languages": language_results,
    }


@router.get("/statistics")
def get_dashboard_statistics():
    """Full statistical validation evidence."""

    report = load_report("statistics")

    return {
        "project": report.get("project"),
        "baseline_model": report.get("baseline_model"),
        "candidate_model": report.get("candidate_model"),
        "difference_definition": report.get(
            "difference_definition"
        ),
        "statistical_method": report.get(
            "statistical_method", {}
        ),
        "summary": report.get("summary", {}),
        "results": report.get("results", []),
    }


@router.get("/recommendations")
def get_dashboard_recommendations():
    """Performance rankings and evidence-aware recommendations."""

    report = load_report("recommendations")

    return {
        "experiment": report.get("experiment"),
        "benchmark_source": report.get("benchmark_source"),
        "statistical_source": report.get("statistical_source"),
        "multiple_testing_correction": report.get(
            "multiple_testing_correction"
        ),
        "recommendations": report.get("recommendations", []),
    }
