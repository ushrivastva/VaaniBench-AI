
from backend.app.evaluation.evaluation_engine import EvaluationEngine

engine = EvaluationEngine()

test_cases = [
    (
        "Hello, welcome to VaaniBench AI.",
        "Hello welcome to Vaani Bench AI"
    ),
    (
        "আজ আবহাওয়া খুব সুন্দর এবং আকাশ পরিষ্কার.",
        "আজ আবহাওয়া খুব সুন্দর এবং আকাশ পরিষ্কার।"
    ),
    (
        "HELLO WORLD!",
        "hello world"
    ),
]

print("\n===== VAANIBENCH NORMALIZATION TEST =====")

for reference, hypothesis in test_cases:
    result = engine.evaluate(reference, hypothesis)

    print("\nReference:", result["reference_text"])
    print("Recognized:", result["recognized_text"])
    print("Normalized reference:", result["normalized_reference"])
    print("Normalized recognized:", result["normalized_hypothesis"])
    print("WER:", result["wer"])
    print("CER:", result["cer"])
