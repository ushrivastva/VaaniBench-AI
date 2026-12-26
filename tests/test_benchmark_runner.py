
from backend.app.evaluation.benchmark_runner import BenchmarkRunner
from backend.app.evaluation.test_dataset import HINDI_TEST_DATASET


runner = BenchmarkRunner()

results = runner.run(
    dataset=HINDI_TEST_DATASET
)

print("\n===== VAANIBENCH REAL BENCHMARK =====")

for result in results:

    print("\nTest ID:", result["id"])

    if result.get("status") == "failed":
        print("Error:", result["error"])
        continue

    print("Transcript:", result["transcript"])
    print("WER:", result["wer"]["wer_percentage"], "%")
    print("CER:", result["cer"]["cer_percentage"], "%")
    print("TTS Latency:", result["tts_latency_seconds"], "seconds")
    print("Audio Duration:", result["audio_metrics"]["duration_seconds"])
    print("Sample Rate:", result["audio_metrics"]["sample_rate"])
    print("ASR Latency:", result["asr_latency_seconds"], "seconds")
    print("Total Benchmark Latency:", result["benchmark_latency_seconds"], "seconds")

# ===== AGGREGATE BENCHMARK REPORT =====

successful = [
    result for result in results
    if result.get("status") != "failed"
]

failed = [
    result for result in results
    if result.get("status") == "failed"
]

if successful:

    average_wer = sum(
        r["wer"]["wer_percentage"] for r in successful
    ) / len(successful)

    average_cer = sum(
        r["cer"]["cer_percentage"] for r in successful
    ) / len(successful)

    average_tts = sum(
        r["tts_latency_seconds"] for r in successful
    ) / len(successful)

    average_asr = sum(
        r["asr_latency_seconds"] for r in successful
    ) / len(successful)

    average_total = sum(
        r["benchmark_latency_seconds"] for r in successful
    ) / len(successful)

    print("\n===== VAANIBENCH AGGREGATE REPORT =====")

    print("Successful tests:", len(successful))
    print("Failed tests:", len(failed))

    print("Average WER:", round(average_wer, 2), "%")
    print("Average CER:", round(average_cer, 2), "%")

    print("Average TTS latency:", round(average_tts, 3), "seconds")
    print("Average ASR latency:", round(average_asr, 3), "seconds")
    print("Average total latency:", round(average_total, 3), "seconds")