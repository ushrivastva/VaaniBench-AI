
from collections import defaultdict
import statistics


class BenchmarkAnalytics:

    @staticmethod
    def percentile(values, percentile):
        if not values:
            return 0.0

        sorted_values = sorted(values)

        index = (len(sorted_values) - 1) * percentile / 100
        lower = int(index)
        upper = min(lower + 1, len(sorted_values) - 1)

        weight = index - lower

        result = (
            sorted_values[lower] * (1 - weight)
            + sorted_values[upper] * weight
        )

        return round(result, 3)

    @staticmethod
    def calculate_statistics(values):
        if not values:
            return {
                "mean": 0.0,
                "median": 0.0,
                "p95": 0.0,
                "min": 0.0,
                "max": 0.0
            }

        return {
            "mean": round(statistics.mean(values), 3),
            "median": round(statistics.median(values), 3),
            "p95": BenchmarkAnalytics.percentile(values, 95),
            "min": round(min(values), 3),
            "max": round(max(values), 3)
        }

    def generate_report(self, results):

        completed = [
            result for result in results
            if result.get("status") == "completed"
        ]

        failed = [
            result for result in results
            if result.get("status") == "failed"
        ]

        language_groups = defaultdict(list)

        for result in completed:
            language_groups[result["language_code"]].append(result)

        language_reports = {}

        for language, language_results in language_groups.items():

            wer_values = [
                result["wer"]["wer_percentage"]
                for result in language_results
            ]

            cer_values = [
                result["cer"]["cer_percentage"]
                for result in language_results
            ]

            tts_values = [
                result["tts_latency_seconds"]
                for result in language_results
            ]

            asr_values = [
                result["asr_latency_seconds"]
                for result in language_results
            ]

            total_values = [
                result["benchmark_latency_seconds"]
                for result in language_results
            ]

            audio_durations = [
                result["audio_metrics"]["duration_seconds"]
                for result in language_results
            ]

            language_reports[language] = {
                "total_tests": len(language_results),
                "average_wer": round(statistics.mean(wer_values), 3),
                "average_cer": round(statistics.mean(cer_values), 3),
                "tts_latency": self.calculate_statistics(tts_values),
                "asr_latency": self.calculate_statistics(asr_values),
                "total_latency": self.calculate_statistics(total_values),
                "average_audio_duration": round(
                    statistics.mean(audio_durations), 3
                )
            }

        return {
            "summary": {
                "total_tests": len(results),
                "completed": len(completed),
                "failed": len(failed),
                "success_rate": round(
                    len(completed) / len(results) * 100, 2
                ) if results else 0.0
            },
            "languages": language_reports
        }
