
from backend.app.evaluation.benchmark_runner import BenchmarkRunner
from backend.app.evaluation.benchmark_analytics import BenchmarkAnalytics


print("\n===== VAANIBENCH ANALYTICS TEST =====")

# Run actual benchmark
runner = BenchmarkRunner()

results = runner.run(
    model="bulbul:v4-flash",
    speaker="shubh_enhi_ads"
)

# Generate analytics
analytics = BenchmarkAnalytics()

report = analytics.generate_report(results)

print("\n===== OVERALL SUMMARY =====")

for key, value in report["summary"].items():
    print(f"{key}: {value}")

print("\n===== LANGUAGE ANALYTICS =====")

for language, metrics in report["languages"].items():

    print(f"\nLanguage: {language}")
    print("Total tests:", metrics["total_tests"])
    print("Average WER:", metrics["average_wer"], "%")
    print("Average CER:", metrics["average_cer"], "%")

    print("TTS latency:", metrics["tts_latency"])
    print("ASR latency:", metrics["asr_latency"])
    print("Total latency:", metrics["total_latency"])

    print(
        "Average audio duration:",
        metrics["average_audio_duration"],
        "seconds"
    )
