
from backend.app.evaluation.wer import calculate_wer

reference = "नमस्ते, वाणीबेंच एआई में आपका स्वागत है।"

hypothesis = "नमस्ते, वानी बेंच एआई में आपका स्वागत है।"

result = calculate_wer(reference, hypothesis)

print("\n===== VAANIBENCH WER RESULTS =====")

for key, value in result.items():
    print(f"{key}: {value}")
