
from collections import defaultdict
from statistics import mean, median, stdev


class RecommendationReliability:

    METRICS = {
        "wer": "wer",
        "cer": "cer",
        "tts_latency": "tts_latency_seconds",
        "asr_latency": "asr_latency_seconds"
    }

    @classmethod
    def extract_metric(cls, result, metric):
        if metric in ("wer", "cer"):
            data = result.get(metric)

            if not data:
                return None

            return data.get(f"{metric}_percentage")

        result_key = cls.METRICS.get(metric, metric)

        return result.get(result_key)
    
    @staticmethod
    def compare_values(baseline, candidate):
        if candidate < baseline:
            return "win"

        if candidate > baseline:
            return "loss"

        return "tie"

    @staticmethod
    def summarize_outcomes(outcomes):
        wins = outcomes.count("win")
        losses = outcomes.count("loss")
        ties = outcomes.count("tie")

        decisive = wins + losses

        return {
            "wins": wins,
            "losses": losses,
            "ties": ties,
            "paired_observations": len(outcomes),
            "win_rate": (
                round(wins / decisive * 100, 2)
                if decisive else None
            )
        }

    @staticmethod
    def calculate_stability(values):
        if not values:
            return None

        average = mean(values)

        return {
            "count": len(values),
            "mean": round(average, 4),
            "median": round(median(values), 4),
            "std_dev": (
                round(stdev(values), 4)
                if len(values) > 1 else 0.0
            ),
            "min": round(min(values), 4),
            "max": round(max(values), 4),
            "coefficient_of_variation": (
                round(stdev(values) / abs(average) * 100, 2)
                if len(values) > 1 and average != 0
                else None
            )
        }

    @classmethod
    def analyze(
        cls,
        comparison_results,
        baseline_model="bulbul:v4-pro"
    ):
        indexed = {}

        # Index observations by model and paired test identity.
        for comparison in comparison_results:
            model = comparison["model"]

            indexed[model] = {}

            for result in comparison.get("results", []):
                if result.get("status") != "completed":
                    continue

                key = (
                    result.get("id"),
                    result.get("repetition"),
                    result.get("language_code")
                )

                indexed[model][key] = result

        if baseline_model not in indexed:
            raise ValueError(
                f"Baseline model not found: {baseline_model}"
            )

        reports = []

        for candidate_model in indexed:
            if candidate_model == baseline_model:
                continue

            baseline_results = indexed[baseline_model]
            candidate_results = indexed[candidate_model]

            common_keys = (
                set(baseline_results)
                & set(candidate_results)
            )

            language_groups = defaultdict(
                lambda: defaultdict(list)
            )

            stability_values = defaultdict(
                lambda: defaultdict(list)
            )

            for key in sorted(common_keys):
                language = key[2]

                baseline = baseline_results[key]
                candidate = candidate_results[key]

                for metric in cls.METRICS:
                    baseline_value = cls.extract_metric(
                        baseline, metric
                    )

                    candidate_value = cls.extract_metric(
                        candidate, metric
                    )

                    if (
                        baseline_value is None
                        or candidate_value is None
                    ):
                        continue

                    outcome = cls.compare_values(
                        baseline_value,
                        candidate_value
                    )

                    language_groups[language][metric].append({
                        "id": key[0],
                        "repetition": key[1],
                        "baseline": baseline_value,
                        "candidate": candidate_value,
                        "outcome": outcome
                    })

                    stability_values[language][
                        metric
                    ].append(candidate_value)

            for language, metric_groups in language_groups.items():
                metric_reports = {}

                for metric, observations in metric_groups.items():
                    outcomes = [
                        item["outcome"]
                        for item in observations
                    ]

                    summary = cls.summarize_outcomes(
                        outcomes
                    )

                    summary["mean_baseline"] = round(
                        mean(item["baseline"] for item in observations),
                        4
                    )

                    summary["mean_candidate"] = round(
                        mean(item["candidate"] for item in observations),
                        4
                    )

                    summary["mean_difference"] = round(
                        mean(
                            item["candidate"] - item["baseline"]
                            for item in observations
                        ),
                        4
                    )

                    # Check whether the same test cases produce
                    # a consistent winner across repetitions.
                    test_outcomes = defaultdict(list)

                    for item in observations:
                        test_outcomes[item["id"]].append(
                            item["outcome"]
                        )

                    repeatable = []

                    for test_id, repeated in test_outcomes.items():
                        decisive = [
                            outcome for outcome in repeated
                            if outcome != "tie"
                        ]

                        if len(decisive) >= 2:
                            repeatable.append(
                                len(set(decisive)) == 1
                            )

                    valid_repeatability = [
                        value for value in repeatable
                        if value is not None
                    ]

                    summary["repeatability"] = (
                        round(
                            sum(valid_repeatability)
                            / len(valid_repeatability) * 100,
                            2
                        )
                        if valid_repeatability else None
                    )

                    summary["repeatability_test_cases"] = len(
                        valid_repeatability
                    )
                    metric_reports[metric] = summary

                reliability = {}

                for metric, values in (
                    stability_values[language].items()
                ):
                    reliability[metric] = (
                        cls.calculate_stability(values)
                    )

                language_pairs = [
                    key for key in common_keys
                    if key[2] == language
                ]

                total_pairs = len(language_pairs)

                if total_pairs < 10:
                    evidence = "low"
                elif total_pairs < 30:
                    evidence = "moderate"
                else:
                    evidence = "larger_sample"

                reports.append({
                    "baseline_model": baseline_model,
                    "candidate_model": candidate_model,
                    "language_code": language,
                    "evidence_level": evidence,
                    "paired_test_count": total_pairs,
                    "metrics": metric_reports,
                    "candidate_stability": reliability
                })

        return reports
