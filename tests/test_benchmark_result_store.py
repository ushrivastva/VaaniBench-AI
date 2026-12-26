
import json
from pathlib import Path
from datetime import datetime, timezone

import pytest

from backend.app.evaluation.benchmark_result_store import (
    BenchmarkResultStore,
)


@pytest.fixture
def store(tmp_path):
    instance = BenchmarkResultStore()
    instance.storage_dir = tmp_path
    return instance


@pytest.fixture
def comparison_results():
    return [
        {
            "model": "bulbul:v4-pro",
            "expected_tests": 100,
            "actual_tests": 100,
            "successful_tests": 95,
            "failed_tests": 5,
        },
        {
            "model": "bulbul:v4-flash",
            "expected_tests": 100,
            "actual_tests": 98,
            "successful_tests": 90,
            "failed_tests": 8,
        },
    ]


def test_init_creates_storage_directory():
    instance = BenchmarkResultStore()

    assert instance.storage_dir.exists()
    assert instance.storage_dir.is_dir()
    assert instance.storage_dir.name == "benchmarks"


def test_save_results_returns_expected_keys(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    assert set(result) == {
        "timestamped_path",
        "latest_path",
        "report",
    }


def test_save_results_creates_both_files(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    timestamped = Path(result["timestamped_path"])
    latest = Path(result["latest_path"])

    assert timestamped.exists()
    assert latest.exists()
    assert timestamped.is_file()
    assert latest.is_file()


def test_save_results_uses_default_experiment_name(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    assert Path(result["latest_path"]).name == "benchmark_latest.json"


def test_save_results_uses_custom_experiment_name(
    store,
    comparison_results,
):
    result = store.save_results(
        comparison_results,
        experiment_name="multilingual_test",
    )

    assert Path(result["latest_path"]).name == (
        "multilingual_test_latest.json"
    )


def test_save_results_generates_timestamped_filename(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    filename = Path(result["timestamped_path"]).name

    assert filename.startswith("benchmark_")
    assert filename.endswith(".json")


def test_save_results_stores_experiment_name(
    store,
    comparison_results,
):
    result = store.save_results(
        comparison_results,
        experiment_name="experiment_alpha",
    )

    assert result["report"]["experiment"] == "experiment_alpha"


def test_save_results_stores_metadata(
    store,
    comparison_results,
):
    metadata = {
        "models": ["bulbul:v4-pro", "bulbul:v4-flash"],
        "languages": ["hi-IN", "ta-IN"],
        "repetitions": 3,
    }

    result = store.save_results(
        comparison_results,
        metadata=metadata,
    )

    assert result["report"]["metadata"] == metadata


def test_save_results_defaults_metadata_to_empty_dict(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    assert result["report"]["metadata"] == {}


@pytest.mark.parametrize("metadata", [None, {}])
def test_save_results_handles_empty_metadata(
    store,
    comparison_results,
    metadata,
):
    result = store.save_results(
        comparison_results,
        metadata=metadata,
    )

    assert result["report"]["metadata"] == {}


def test_save_results_calculates_summary(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    assert result["report"]["summary"] == {
        "total_comparisons": 2,
        "expected_tests": 200,
        "actual_tests": 198,
        "completed_tests": 185,
        "failed_tests": 13,
    }


def test_save_results_handles_empty_comparison_results(store):
    result = store.save_results([])

    assert result["report"]["summary"] == {
        "total_comparisons": 0,
        "expected_tests": 0,
        "actual_tests": 0,
        "completed_tests": 0,
        "failed_tests": 0,
    }

    assert result["report"]["comparison_results"] == []


def test_save_results_handles_missing_summary_fields(store):
    comparisons = [
        {"model": "bulbul:v4-pro"},
        {"model": "bulbul:v4-flash", "successful_tests": 4},
    ]

    result = store.save_results(comparisons)

    assert result["report"]["summary"] == {
        "total_comparisons": 2,
        "expected_tests": 0,
        "actual_tests": 0,
        "completed_tests": 4,
        "failed_tests": 0,
    }


def test_saved_json_matches_returned_report(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    with open(result["latest_path"], encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report == result["report"]


def test_both_files_contain_same_json(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    with open(result["timestamped_path"], encoding="utf-8") as file:
        timestamped_report = json.load(file)

    with open(result["latest_path"], encoding="utf-8") as file:
        latest_report = json.load(file)

    assert timestamped_report == latest_report


def test_save_results_preserves_unicode(
    store,
):
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "text": "नमस्ते, வணக்கம், বাংলা",
        }
    ]

    result = store.save_results(comparisons)

    content = Path(result["latest_path"]).read_text(
        encoding="utf-8"
    )

    assert "नमस्ते" in content
    assert "வணக்கம்" in content
    assert "বাংলা" in content


def test_save_results_serializes_non_json_values_as_strings(store):
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "created": datetime(2026, 12, 26, tzinfo=timezone.utc),
        }
    ]

    result = store.save_results(comparisons)

    with open(result["latest_path"], encoding="utf-8") as file:
        saved_report = json.load(file)

    assert isinstance(
        saved_report["comparison_results"][0]["created"],
        str,
    )


def test_save_results_rejects_nan_before_writing_files(store):
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "score": float("nan"),
        }
    ]

    with pytest.raises(ValueError):
        store.save_results(comparisons)

    assert list(store.storage_dir.iterdir()) == []


def test_save_results_rejects_infinity_before_writing_files(store):
    comparisons = [
        {
            "model": "bulbul:v4-pro",
            "score": float("inf"),
        }
    ]

    with pytest.raises(ValueError):
        store.save_results(comparisons)

    assert list(store.storage_dir.iterdir()) == []


def test_save_results_propagates_write_failure(
    store,
    comparison_results,
    monkeypatch,
):
    def failing_write(*args, **kwargs):
        raise OSError("Disk write failed")

    monkeypatch.setattr(Path, "write_text", failing_write)

    with pytest.raises(OSError, match="Disk write failed"):
        store.save_results(comparison_results)


def test_save_results_propagates_replace_failure(
    store,
    comparison_results,
    monkeypatch,
):
    def failing_replace(self, target):
        raise OSError("File replacement failed")

    monkeypatch.setattr(Path, "replace", failing_replace)

    with pytest.raises(OSError, match="File replacement failed"):
        store.save_results(comparison_results)


def test_save_results_overwrites_latest_report(
    store,
):
    first = store.save_results(
        [{"model": "bulbul:v4-pro", "successful_tests": 10}]
    )

    latest_path = Path(first["latest_path"])

    second = store.save_results(
        [{"model": "bulbul:v4-flash", "successful_tests": 20}]
    )

    assert Path(second["latest_path"]) == latest_path

    with open(latest_path, encoding="utf-8") as file:
        saved_report = json.load(file)

    assert saved_report["comparison_results"][0]["model"] == (
        "bulbul:v4-flash"
    )


def test_save_results_returns_string_paths(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    assert isinstance(result["timestamped_path"], str)
    assert isinstance(result["latest_path"], str)


def test_save_results_report_contains_created_at(
    store,
    comparison_results,
):
    result = store.save_results(comparison_results)

    created_at = result["report"]["created_at"]

    parsed = datetime.fromisoformat(created_at)

    assert parsed.tzinfo is not None
    assert parsed.utcoffset().total_seconds() == 0
