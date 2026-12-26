
from backend.app.evaluation.benchmark_statistics import (
    calculate_statistics
)

latencies = [1.2, 1.0, 1.5, 0.9, 1.4]

result = calculate_statistics(latencies)

print("\n===== VAANIBENCH STATISTICS TEST =====")

for metric, value in result.items():
    print(f"{metric}: {value}")
