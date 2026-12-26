
import math

from backend.app.evaluation.benchmark_runner import BenchmarkRunner

from backend.app.evaluation.comparison_registry import (
    MODEL_REGISTRY,
    validate_model_speaker
)

from backend.app.evaluation.benchmark_statistics import (
    calculate_statistics
)

from backend.app.evaluation.dataset_registry import (
    get_all_datasets
)


class ComparisonRunner:

    def __init__(self, benchmark_runner=None):
        self.benchmark_runner = (
            benchmark_runner or BenchmarkRunner()
        )

    @staticmethod
    def is_valid_number(value):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    def calculate_average(self, results, metric_path):
        values = []

        for result in results:
            value = result

            try:
                for key in metric_path:
                    value = value[key]

                if self.is_valid_number(value):
                    values.append(float(value))

            except (KeyError, TypeError):
                continue

        if not values:
            return None

        return round(sum(values) / len(values), 4)

    def calculate_latency_statistics(self, results, metric):
        values = [
            result.get(metric)
            for result in results
            if self.is_valid_number(result.get(metric))
        ]

        return (
            calculate_statistics(values)
            if values else {}
        )

    def get_successful_results(self, results):
        return [
            result
            for result in results
            if (
                result.get("status") == "completed"
                and isinstance(result.get("wer"), dict)
                and isinstance(result.get("cer"), dict)
                and self.is_valid_number(
                    result["wer"].get("wer_percentage")
                )
                and self.is_valid_number(
                    result["cer"].get("cer_percentage")
                )
            )
        ]

    def calculate_summary(self, results):
        if not results:
            return {}

        return {
            "average_wer": self.calculate_average(
                results,
                ["wer", "wer_percentage"]
            ),
            "average_cer": self.calculate_average(
                results,
                ["cer", "cer_percentage"]
            ),
            "tts_latency": self.calculate_latency_statistics(
                results,
                "tts_latency_seconds"
            ),
            "asr_latency": self.calculate_latency_statistics(
                results,
                "asr_latency_seconds"
            ),
            "total_latency": self.calculate_latency_statistics(
                results,
                "benchmark_latency_seconds"
            )
        }

    def calculate_language_summaries(self, results):
        languages = sorted({
            result["language_code"]
            for result in results
            if result.get("language_code")
        })

        summaries = {}

        for language in languages:
            language_results = [
                result
                for result in results
                if result.get("language_code") == language
            ]

            summaries[language] = {
                "successful_tests": len(language_results),
                "summary": self.calculate_summary(
                    language_results
                )
            }

        return summaries

    @staticmethod
    def validate_inputs(dataset, models, repetitions):
        if not isinstance(dataset, list) or not dataset:
            raise ValueError("Dataset must be a non-empty list")

        if (
            isinstance(repetitions, bool)
            or not isinstance(repetitions, int)
            or repetitions < 1
        ):
            raise ValueError(
                "Repetitions must be a positive integer"
            )

        if not isinstance(models, list) or not models:
            raise ValueError("Models must be a non-empty list")

        if len(models) != len(set(models)):
            raise ValueError("Duplicate models are not allowed")

        dataset_ids = [
            item.get("id")
            for item in dataset
        ]

        if any(identifier is None for identifier in dataset_ids):
            raise ValueError("Every dataset item must have an ID")

        if len(dataset_ids) != len(set(dataset_ids)):
            raise ValueError("Duplicate dataset IDs are not allowed")

        for item in dataset:
            required = (
                "text",
                "language_code",
                "category",
                "difficulty"
            )

            missing = [
                key for key in required
                if key not in item
            ]

            if missing:
                raise ValueError(
                    f"Dataset item {item.get('id')} "
                    f"is missing fields: {missing}"
                )

    @staticmethod
    def create_failure_record(
        test_case,
        model,
        speaker,
        repetition,
        error
    ):
        return {
            "id": test_case["id"],
            "reference_text": test_case["text"],
            "language_code": test_case["language_code"],
            "category": test_case.get("category"),
            "difficulty": test_case.get("difficulty"),
            "model": model,
            "speaker": speaker,
            "repetition": repetition,
            "status": "failed",
            "error": str(error)
        }

    def run(
        self,
        dataset=None,
        models=None,
        repetitions=3
    ) -> list:

        if dataset is None:
            dataset = get_all_datasets()

        if models is None:
            models = [
                "bulbul:v4-pro",
                "bulbul:v4-flash"
            ]

        self.validate_inputs(
            dataset,
            models,
            repetitions
        )

        comparison_results = []

        for model in models:

            if model not in MODEL_REGISTRY:
                raise ValueError(
                    f"Unsupported model: {model}"
                )

            speakers = MODEL_REGISTRY[model]["speakers"]

            if not speakers:
                raise ValueError(
                    f"No registered speakers for {model}"
                )

            for speaker in speakers:

                print(
                    f"\nComparing model={model}, "
                    f"speaker={speaker}"
                )

                all_results = []
                validation_error = None

                try:
                    validate_model_speaker(model, speaker)

                except Exception as error:
                    validation_error = str(error)

                if validation_error is None:

                    for repetition in range(
                        1,
                        repetitions + 1
                    ):
                        print(
                            f"\nRepetition "
                            f"{repetition}/{repetitions}"
                        )

                        try:
                            results = self.benchmark_runner.run(
                                dataset=dataset,
                                model=model,
                                speaker=speaker
                            )

                            returned_ids = set()

                            for result in results:
                                result = dict(result)
                                result["repetition"] = repetition
                                result["model"] = model
                                result["speaker"] = speaker

                                returned_ids.add(result.get("id"))
                                all_results.append(result)

                            # Preserve missing test cases explicitly.
                            for test_case in dataset:
                                if test_case["id"] not in returned_ids:
                                    all_results.append(
                                        self.create_failure_record(
                                            test_case,
                                            model,
                                            speaker,
                                            repetition,
                                            "Benchmark runner did not return this test case"
                                        )
                                    )

                        except Exception as error:
                            print(
                                f"Repetition {repetition} failed: "
                                f"{error}"
                            )

                            for test_case in dataset:
                                all_results.append(
                                    self.create_failure_record(
                                        test_case,
                                        model,
                                        speaker,
                                        repetition,
                                        error
                                    )
                                )

                else:
                    for repetition in range(
                        1,
                        repetitions + 1
                    ):
                        for test_case in dataset:
                            all_results.append(
                                self.create_failure_record(
                                    test_case,
                                    model,
                                    speaker,
                                    repetition,
                                    validation_error
                                )
                            )

                successful = self.get_successful_results(
                    all_results
                )

                failed = [
                    result
                    for result in all_results
                    if result not in successful
                ]

                expected_tests = len(dataset) * repetitions

                if not successful:
                    status = "failed"
                elif failed:
                    status = "partial_failure"
                else:
                    status = "success"

                comparison_results.append({
                    "model": model,
                    "speaker": speaker,
                    "status": status,
                    "dataset_size": len(dataset),
                    "repetitions": repetitions,
                    "expected_tests": expected_tests,
                    "actual_tests": len(all_results),
                    "successful_tests": len(successful),
                    "failed_tests": len(failed),
                    "summary": self.calculate_summary(
                        successful
                    ),
                    "language_summaries": (
                        self.calculate_language_summaries(
                            successful
                        )
                    ),
                    "results": all_results
                })

                print(f"\nStatus: {status}")
                print(
                    f"Successful: {len(successful)}/"
                    f"{expected_tests}"
                )
                print(f"Failed: {len(failed)}")

        return comparison_results
