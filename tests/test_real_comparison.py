
from backend.app.evaluation.comparison_runner import ComparisonRunner

TEST_DATASET = [
    {
        "id": "hi_compare_001",
        "text": "नमस्ते, वाणीबेंच एआई में आपका स्वागत है।",
        "language_code": "hi-IN",
        "category": "greeting",
        "difficulty": "easy"
    }
]

runner = ComparisonRunner()

results = runner.run(
    dataset=TEST_DATASET,
    models=[
        "bulbul:v3"
    ],
    repetitions=3
)

print("\n===== VAANIBENCH REPEATED COMPARISON =====")

for result in results:

    print("\nModel:", result["model"])
    print("Speaker:", result["speaker"])
    print("Status:", result["status"])

    print("Successful tests:", result["successful_tests"])
    print("Failed tests:", result["failed_tests"])

    for metric, value in result["summary"].items():
        print(f"{metric}: {value}")

    if result.get("error"):
        print("Error:", result["error"])

    for test in result["results"]:
        if test.get("status") == "failed":
            print("Test error:", test.get("error"))
