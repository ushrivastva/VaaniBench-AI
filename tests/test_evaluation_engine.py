
from backend.app.evaluation.evaluation_engine import (
    EvaluationEngine
)

reference = "नमस्ते, वाणीबेंच एआई में आपका स्वागत है।"

hypothesis = "नमस्ते, वानी बेंच एआई में आपका स्वागत है।"

engine = EvaluationEngine()

result = engine.evaluate(
    reference,
    hypothesis
)

print("\n===== VAANIBENCH COMPLETE EVALUATION =====")

print("WER:", result["wer"])
print("CER:", result["cer"])
