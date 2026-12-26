
from collections import Counter

from backend.app.evaluation.benchmark_runner import BenchmarkRunner


print("\n===== VAANIBENCH MULTILINGUAL BENCHMARK =====")

runner = BenchmarkRunner()

results = runner.run(
    model="bulbul:v4-flash",
    speaker="shubh_enhi_ads"
)

completed = [
    result for result in results
    if result["status"] == "completed"
]

failed = [
    result for result in results
    if result["status"] == "failed"
]

print("\n===== BENCHMARK SUMMARY =====")

print("Total test cases:", len(results))
print("Completed:", len(completed))
print("Failed:", len(failed))

print("\n===== LANGUAGE SUMMARY =====")

language_counts = Counter(
    result["language_code"] for result in completed
)

for language, count in language_counts.items():
    print(f"{language}: {count} successful tests")

print("\n===== RESULTS =====")

for result in results:
    print(
        result["id"],
        result["language_code"],
        result["status"]
    )
