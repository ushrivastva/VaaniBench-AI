
from backend.app.evaluation.cer import calculate_cer

reference = "नमस्ते, वाणीबेंच एआई में आपका स्वागत है।"

hypothesis = "नमस्ते, वानी बेंच एआई में आपका स्वागत है।"

result = calculate_cer(reference, hypothesis)

print("\n===== VAANIBENCH CER RESULTS =====")

for key, value in result.items():
    print(f"{key}: {value}")
