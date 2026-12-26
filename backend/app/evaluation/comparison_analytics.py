
from collections import defaultdict
from statistics import mean, median, stdev


class ComparisonAnalytics:

    @staticmethod
    def get_statistics(values):
        if not values:
            return None

        values = sorted(values)
        count = len(values)

        p95_index = max(0, int(0.95 * (count - 1) + 0.5))

        return {
            "count": count,
            "mean": round(mean(values), 4),
            "median": round(median(values), 4),
            "std_dev": round(stdev(values), 4) if count > 1 else 0.0,
            "min": round(values[0], 4),
            "max": round(values[-1], 4),
            "p95": round(values[p95_index], 4)
        }

    @staticmethod
    def improvement_percentage(baseline, candidate):
        if baseline is None or candidate is None or baseline == 0:
            return None

        return round(
            ((baseline - candidate) / baseline) * 100,
            2
        )

    @classmethod
    def _extract_metrics(cls, results):
        metrics = defaultdict(list)

        for result in results:
            if result.get("status") != "completed":
                continue

            language = result.get("language_code")
            if not language:
                continue

            if result.get("wer"):
                metrics[language, "wer"].append(
                    result["wer"]["wer_percentage"]
                )

            if result.get("cer"):
                metrics[language, "cer"].append(
                    result["cer"]["cer_percentage"]
                )

            for metric in [
                "tts_latency_seconds",
                "asr_latency_seconds"
            ]:
                value = result.get(metric)
                if value is not None:
                    metrics[language, metric].append(value)

        return metrics

    @classmethod
    def analyze_by_language(cls, comparison_results):
        reports = []

        for comparison in comparison_results:
            metrics = cls._extract_metrics(
                comparison.get("results", [])
            )

            languages = sorted({
                language for language, metric in metrics
            })

            for language in languages:
                reports.append({
                    "model": comparison["model"],
                    "speaker": comparison["speaker"],
                    "language_code": language,
                    "metrics": {
                        "wer": cls.get_statistics(
                            metrics[language, "wer"]
                        ),
                        "cer": cls.get_statistics(
                            metrics[language, "cer"]
                        ),
                        "tts_latency": cls.get_statistics(
                            metrics[language, "tts_latency_seconds"]
                        ),
                        "asr_latency": cls.get_statistics(
                            metrics[language, "asr_latency_seconds"]
                        )
                    }
                })

        return reports

    @classmethod
    def compare_paired_models(
        cls,
        comparison_results,
        baseline_model="bulbul:v4-pro"
    ):
        indexed = {}

        for comparison in comparison_results:
            model = comparison["model"]

            for result in comparison.get("results", []):
                if result.get("status") != "completed":
                    continue

                key = (
                    result.get("id"),
                    result.get("repetition"),
                    result.get("language_code")
                )

                indexed.setdefault(model, {})[key] = result

        if baseline_model not in indexed:
            raise ValueError(
                f"Baseline model not found: {baseline_model}"
            )

        baseline = indexed[baseline_model]
        reports = []

        for model, model_results in indexed.items():
            if model == baseline_model:
                continue

            common_keys = sorted(
                set(baseline) & set(model_results)
            )

            language_groups = defaultdict(list)

            for key in common_keys:
                base = baseline[key]
                candidate = model_results[key]

                language = key[2]

                for metric, path in [
                    ("wer", "wer"),
                    ("cer", "cer")
                ]:
                    if base.get(path) and candidate.get(path):
                        language_groups[language, metric].append(
                            (
                                base[path][f"{metric}_percentage"],
                                candidate[path][f"{metric}_percentage"]
                            )
                        )

                for metric in [
                    "tts_latency_seconds",
                    "asr_latency_seconds"
                ]:
                    if (
                        base.get(metric) is not None
                        and candidate.get(metric) is not None
                    ):
                        language_groups[language, metric].append(
                            (base[metric], candidate[metric])
                        )

            languages = sorted({
                language for language, metric in language_groups
            })

            for language in languages:
                metrics = {}

                for metric in [
                    "wer",
                    "cer",
                    "tts_latency_seconds",
                    "asr_latency_seconds"
                ]:
                    pairs = language_groups[language, metric]

                    baseline_values = [pair[0] for pair in pairs]
                    candidate_values = [pair[1] for pair in pairs]

                    baseline_mean = (
                        mean(baseline_values)
                        if baseline_values else None
                    )
                    candidate_mean = (
                        mean(candidate_values)
                        if candidate_values else None
                    )

                    metrics[metric] = {
                        "baseline_mean": (
                            round(baseline_mean, 4)
                            if baseline_mean is not None else None
                        ),
                        "candidate_mean": (
                            round(candidate_mean, 4)
                            if candidate_mean is not None else None
                        ),
                        "improvement_percentage": (
                            cls.improvement_percentage(
                                baseline_mean,
                                candidate_mean
                            )
                        ),
                        "paired_observations": len(pairs)
                    }

                reports.append({
                    "baseline_model": baseline_model,
                    "candidate_model": model,
                    "language_code": language,
                    "metrics": metrics
                })

        return reports
