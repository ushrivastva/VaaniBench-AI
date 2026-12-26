
import json
from pathlib import Path
from datetime import datetime, timezone


class BenchmarkResultStore:

    def __init__(self):
        self.storage_dir = (
            Path(__file__).resolve().parents[2]
            / "storage"
            / "benchmarks"
        )

        self.storage_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def save_results(
        self,
        comparison_results,
        experiment_name="benchmark",
        metadata=None
    ):
        timestamp = datetime.now(
            timezone.utc
        ).strftime("%Y%m%d_%H%M%S")

        created_at = datetime.now(
            timezone.utc
        ).isoformat()

        report = {
            "experiment": experiment_name,
            "created_at": created_at,
            "metadata": metadata or {},
            "summary": {
                "total_comparisons": len(comparison_results),
                "expected_tests": sum(
                    item.get("expected_tests", 0)
                    for item in comparison_results
                ),
                "actual_tests": sum(
                    item.get("actual_tests", 0)
                    for item in comparison_results
                ),
                "completed_tests": sum(
                    item.get("successful_tests", 0)
                    for item in comparison_results
                ),
                "failed_tests": sum(
                    item.get("failed_tests", 0)
                    for item in comparison_results
                )
            },
            "comparison_results": comparison_results
        }

        timestamped_path = (
            self.storage_dir
            / f"{experiment_name}_{timestamp}.json"
        )

        latest_path = (
            self.storage_dir
            / f"{experiment_name}_latest.json"
        )

        # Serialize before writing either file.
        serialized = json.dumps(
            report,
            indent=4,
            ensure_ascii=False,
            default=str,
            allow_nan=False
        )

        for file_path in (timestamped_path, latest_path):
            temporary_path = file_path.with_suffix(".tmp")

            temporary_path.write_text(
                serialized,
                encoding="utf-8"
            )

            temporary_path.replace(file_path)

        print(f"\nTimestamped report: {timestamped_path}")
        print(f"Latest report: {latest_path}")

        return {
            "timestamped_path": str(timestamped_path),
            "latest_path": str(latest_path),
            "report": report
        }
