
import pytest

from backend.app.evaluation import comparison_runner as comparison_module
from backend.app.evaluation.comparison_runner import ComparisonRunner


class MockBenchmarkRunner:

    def run(self, dataset=None, model=None, speaker=None):
        return [
            {
                "id": item["id"],
                "reference_text": item["text"],
                "language_code": item["language_code"],
                "status": "completed",
                "wer": {
                    "wer": 0.05,
                    "wer_percentage": 5.0
                },
                "cer": {
                    "cer": 0.02,
                    "cer_percentage": 2.0
                },
                "tts_latency_seconds": 0.8,
                "asr_latency_seconds": 0.3,
                "benchmark_latency_seconds": 1.2
            }
            for item in dataset
        ]


@pytest.fixture
def dataset():
    return [
        {
            "id": "test_001",
            "text": "नमस्ते",
            "language_code": "hi-IN",
            "category": "greeting",
            "difficulty": "easy"
        },
        {
            "id": "test_002",
            "text": "आप कैसे हैं?",
            "language_code": "hi-IN",
            "category": "conversation",
            "difficulty": "medium"
        }
    ]


@pytest.fixture
def runner(monkeypatch):
    # Keep this test independent of external speaker validation.
    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        lambda model, speaker: True
    )

    return ComparisonRunner(
        benchmark_runner=MockBenchmarkRunner()
    )


def test_comparison_runner_accepts_valid_dataset(runner, dataset):
    model = "bulbul:v4-pro"

    results = runner.run(
        dataset=dataset,
        models=[model],
        repetitions=1
    )

    assert len(results) > 0

    comparison = results[0]

    assert comparison["status"] == "success"
    assert comparison["model"] == model
    assert comparison["dataset_size"] == 2
    assert comparison["repetitions"] == 1
    assert comparison["expected_tests"] == 2
    assert comparison["actual_tests"] == 2
    assert comparison["successful_tests"] == 2
    assert comparison["failed_tests"] == 0

    assert comparison["summary"]["average_wer"] == pytest.approx(5.0)
    assert comparison["summary"]["average_cer"] == pytest.approx(2.0)

    assert len(comparison["results"]) == 2


def test_comparison_runner_creates_language_summary(runner, dataset):
    results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=1
    )

    comparison = results[0]

    assert "hi-IN" in comparison["language_summaries"]

    language_summary = comparison["language_summaries"]["hi-IN"]

    assert language_summary["successful_tests"] == 2
    assert language_summary["summary"]["average_wer"] == pytest.approx(5.0)


def test_comparison_runner_rejects_missing_dataset_fields(runner):
    invalid_dataset = [
        {"id": "test_001"}
    ]

    with pytest.raises(ValueError, match="missing fields"):
        runner.run(
            dataset=invalid_dataset,
            models=["bulbul:v4-pro"],
            repetitions=1
        )


def test_comparison_runner_rejects_duplicate_dataset_ids(runner, dataset):
    duplicate_dataset = dataset + [dataset[0].copy()]

    with pytest.raises(ValueError, match="Duplicate dataset IDs"):
        runner.run(
            dataset=duplicate_dataset,
            models=["bulbul:v4-pro"],
            repetitions=1
        )


def test_comparison_runner_rejects_invalid_repetitions(runner, dataset):
    with pytest.raises(ValueError, match="positive integer"):
        runner.run(
            dataset=dataset,
            models=["bulbul:v4-pro"],
            repetitions=0
        )


def test_comparison_runner_marks_missing_results_as_failures(
    dataset,
    monkeypatch
):
    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        lambda model, speaker: True
    )

    class IncompleteBenchmarkRunner:
        def run(self, dataset=None, model=None, speaker=None):
            # Deliberately return only the first test case.
            item = dataset[0]

            return [{
                "id": item["id"],
                "language_code": item["language_code"],
                "status": "completed",
                "wer": {"wer_percentage": 5.0},
                "cer": {"cer_percentage": 2.0},
                "tts_latency_seconds": 0.8,
                "asr_latency_seconds": 0.3,
                "benchmark_latency_seconds": 1.2
            }]

    runner = ComparisonRunner(
        benchmark_runner=IncompleteBenchmarkRunner()
    )

    results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=1
    )

    comparison = results[0]

    assert comparison["status"] == "partial_failure"
    assert comparison["successful_tests"] == 1
    assert comparison["failed_tests"] == 1
    assert comparison["actual_tests"] == 2

@pytest.mark.parametrize(
    "value, expected",
    [
        (1, True),
        (1.5, True),
        (0, True),
        (True, False),
        (False, False),
        (float("nan"), False),
        (float("inf"), False),
        (-float("inf"), False),
        ("1.5", False),
        (None, False),
    ],
)
def test_is_valid_number(value, expected):
    assert ComparisonRunner.is_valid_number(value) is expected


def test_calculate_average_skips_invalid_nested_values(runner):
    results = [
        {"metrics": {"score": 10}},
        {"metrics": {"score": 20}},
        {"metrics": {}},
        {"metrics": None},
        {},
        {"metrics": {"score": float("nan")}},
        {"metrics": {"score": True}},
    ]

    assert runner.calculate_average(
        results, ["metrics", "score"]
    ) == 15.0


def test_calculate_average_returns_none_without_valid_values(runner):
    results = [
        {},
        {"metrics": {"score": float("inf")}},
        {"metrics": {"score": "invalid"}},
    ]

    assert runner.calculate_average(
        results, ["metrics", "score"]
    ) is None


def test_calculate_latency_statistics_returns_empty_for_invalid_values(runner):
    results = [
        {"tts_latency_seconds": float("nan")},
        {"tts_latency_seconds": float("inf")},
        {"tts_latency_seconds": None},
        {"tts_latency_seconds": True},
    ]

    assert runner.calculate_latency_statistics(
        results, "tts_latency_seconds"
    ) == {}


def test_calculate_latency_statistics_uses_valid_values(runner, monkeypatch):
    captured = {}

    def fake_statistics(values):
        captured["values"] = values
        return {"mean": 0.5}

    monkeypatch.setattr(
        comparison_module,
        "calculate_statistics",
        fake_statistics
    )

    results = [
        {"tts_latency_seconds": 0.4},
        {"tts_latency_seconds": 0.6},
        {"tts_latency_seconds": float("nan")},
        {"tts_latency_seconds": True},
    ]

    assert runner.calculate_latency_statistics(
        results, "tts_latency_seconds"
    ) == {"mean": 0.5}

    assert captured["values"] == [0.4, 0.6]


def test_get_successful_results_filters_invalid_records(runner):
    valid = {
        "status": "completed",
        "wer": {"wer_percentage": 5.0},
        "cer": {"cer_percentage": 2.0},
    }

    results = [
        valid,
        {"status": "failed"},
        {"status": "completed", "wer": {}, "cer": {}},
        {
            "status": "completed",
            "wer": {"wer_percentage": float("nan")},
            "cer": {"cer_percentage": 2.0},
        },
        {
            "status": "completed",
            "wer": {"wer_percentage": 5.0},
            "cer": {"cer_percentage": True},
        },
        {
            "status": "completed",
            "wer": None,
            "cer": {},
        },
    ]

    assert runner.get_successful_results(results) == [valid]


def test_calculate_summary_returns_empty_for_no_results(runner):
    assert runner.calculate_summary([]) == {}


def test_calculate_language_summaries_ignores_missing_languages(runner):
    results = [
        {
            "language_code": "ta-IN",
            "status": "completed",
            "wer": {"wer_percentage": 5.0},
            "cer": {"cer_percentage": 2.0},
        },
        {
            "language_code": "hi-IN",
            "status": "completed",
            "wer": {"wer_percentage": 4.0},
            "cer": {"cer_percentage": 1.0},
        },
        {
            "language_code": None,
        },
        {
            "language_code": "",
        },
    ]

    summaries = runner.calculate_language_summaries(results)

    assert list(summaries) == ["hi-IN", "ta-IN"]
    assert summaries["hi-IN"]["successful_tests"] == 1
    assert summaries["ta-IN"]["successful_tests"] == 1

@pytest.mark.parametrize(
    "dataset, models, repetitions, message",
    [
        ([], ["bulbul:v4-pro"], 1, "non-empty list"),
        (None, ["bulbul:v4-pro"], 1, "non-empty list"),
        ("invalid", ["bulbul:v4-pro"], 1, "non-empty list"),
        ([{"id": "x"}], [], 1, "Models must be a non-empty list"),
        ([{"id": "x"}], None, 1, "Models must be a non-empty list"),
        ([{"id": "x"}], "invalid", 1, "Models must be a non-empty list"),
        ([{"id": "x"}], ["bulbul:v4-pro"], True, "positive integer"),
        ([{"id": "x"}], ["bulbul:v4-pro"], 1.5, "positive integer"),
        ([{"id": "x"}], ["bulbul:v4-pro"], -1, "positive integer"),
        ([{"id": "x"}], ["bulbul:v4-pro", "bulbul:v4-pro"], 1, "Duplicate models"),
        ([{"text": "hello"}], ["bulbul:v4-pro"], 1, "Every dataset item must have an ID"),
    ],
)
def test_validate_inputs_rejects_invalid_inputs(
    dataset, models, repetitions, message
):
    with pytest.raises(ValueError, match=message):
        ComparisonRunner.validate_inputs(
            dataset, models, repetitions
        )

def test_comparison_runner_rejects_unsupported_model(runner, dataset):
    with pytest.raises(ValueError, match="Unsupported model"):
        runner.run(
            dataset=dataset,
            models=["unsupported-model"],
            repetitions=1
        )


def test_comparison_runner_rejects_model_without_speakers(
    runner, dataset, monkeypatch
):
    monkeypatch.setattr(
        comparison_module,
        "MODEL_REGISTRY",
        {"empty-model": {"speakers": []}}
    )

    with pytest.raises(ValueError, match="No registered speakers"):
        runner.run(
            dataset=dataset,
            models=["empty-model"],
            repetitions=1
        )


def test_comparison_runner_records_speaker_validation_failure(
    dataset, monkeypatch
):
    def reject_speaker(model, speaker):
        raise ValueError("Speaker is unavailable")

    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        reject_speaker
    )

    runner = ComparisonRunner(
        benchmark_runner=MockBenchmarkRunner()
    )

    results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=2
    )

    comparison = results[0]

    assert comparison["status"] == "failed"
    assert comparison["successful_tests"] == 0
    assert comparison["failed_tests"] == 4
    assert comparison["actual_tests"] == 4
    assert all(
        "Speaker is unavailable" in result["error"]
        for result in comparison["results"]
    )


def test_comparison_runner_records_benchmark_exception(
    dataset, monkeypatch
):
    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        lambda model, speaker: True
    )

    class FailingBenchmarkRunner:
        def run(self, dataset=None, model=None, speaker=None):
            raise RuntimeError("Benchmark API failed")

    runner = ComparisonRunner(
        benchmark_runner=FailingBenchmarkRunner()
    )

    results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=2
    )

    comparison = results[0]

    assert comparison["status"] == "failed"
    assert comparison["successful_tests"] == 0
    assert comparison["failed_tests"] == 4
    assert all(
        "Benchmark API failed" in result["error"]
        for result in comparison["results"]
    )


def test_comparison_runner_marks_invalid_completed_results_as_failed(
    dataset, monkeypatch
):
    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        lambda model, speaker: True
    )

    class InvalidBenchmarkRunner:
        def run(self, dataset=None, model=None, speaker=None):
            return [
                {
                    "id": item["id"],
                    "language_code": item["language_code"],
                    "status": "completed",
                    "wer": {},
                    "cer": {},
                }
                for item in dataset
            ]

    runner = ComparisonRunner(
        benchmark_runner=InvalidBenchmarkRunner()
    )

    results = runner.run(
        dataset=dataset,
        models=["bulbul:v4-pro"],
        repetitions=1
    )

    comparison = results[0]

    assert comparison["status"] == "failed"
    assert comparison["successful_tests"] == 0
    assert comparison["failed_tests"] == 2
    assert comparison["summary"] == {}
    assert comparison["language_summaries"] == {}


def test_comparison_runner_uses_default_dataset_and_models(
    monkeypatch
):
    dataset = [
        {
            "id": "default_001",
            "text": "Hello",
            "language_code": "en-IN",
            "category": "greeting",
            "difficulty": "easy",
        }
    ]

    monkeypatch.setattr(
        comparison_module,
        "get_all_datasets",
        lambda: dataset
    )

    monkeypatch.setattr(
        comparison_module,
        "MODEL_REGISTRY",
        {
            "bulbul:v4-pro": {"speakers": ["speaker_a"]},
            "bulbul:v4-flash": {"speakers": ["speaker_b"]},
        }
    )

    monkeypatch.setattr(
        comparison_module,
        "validate_model_speaker",
        lambda model, speaker: True
    )

    runner = ComparisonRunner(
        benchmark_runner=MockBenchmarkRunner()
    )

    results = runner.run(repetitions=1)

    assert len(results) == 2
    assert {item["model"] for item in results} == {
        "bulbul:v4-pro",
        "bulbul:v4-flash",
    }
    assert all(item["status"] == "success" for item in results)