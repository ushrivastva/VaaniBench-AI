
from collections import defaultdict
import math

import numpy as np
from scipy.stats import rankdata, wilcoxon


class StatisticalValidation:

    METRICS = {
        "wer": "wer",
        "cer": "cer",
        "tts_latency": "tts_latency_seconds",
        "asr_latency": "asr_latency_seconds"
    }

    @staticmethod
    def extract_metric(result, metric):
        if metric in ("wer", "cer"):
            data = result.get(metric)

            if not isinstance(data, dict):
                return None

            value = data.get(f"{metric}_percentage")

        else:
            field = StatisticalValidation.METRICS.get(
                metric, metric
            )
            value = result.get(field)

        if isinstance(value, bool):
            return None

        if not isinstance(value, (int, float)):
            return None

        if not math.isfinite(value):
            return None

        return float(value)

    @classmethod
    def build_pairs(
        cls,
        comparison_results,
        baseline_model,
        candidate_model,
        language_code,
        metric
    ):
        indexed = {
            baseline_model: {},
            candidate_model: {}
        }

        for comparison in comparison_results:
            model = comparison.get("model")

            if model not in indexed:
                continue

            comparison_speaker = comparison.get("speaker")

            for result in comparison.get("results", []):

                if (
                    result.get("status") != "completed"
                    or result.get("language_code") != language_code
                ):
                    continue

                speaker = result.get(
                    "speaker",
                    comparison_speaker
                )

                key = (
                    result.get("id"),
                    result.get("repetition"),
                    speaker
                )

                if key[0] is None or key[1] is None:
                    continue

                value = cls.extract_metric(result, metric)

                if value is None:
                    continue

                if key in indexed[model]:
                    raise ValueError(
                        f"Duplicate observation for {model}: {key}"
                    )

                indexed[model][key] = value

        baseline = indexed[baseline_model]
        candidate = indexed[candidate_model]

        common = sorted(
            set(baseline) & set(candidate),
            key=lambda item: (
                str(item[0]),
                str(item[1]),
                str(item[2])
            )
        )

        pairs = []

        for key in common:
            baseline_value = baseline[key]
            candidate_value = candidate[key]

            pairs.append({
                "test_id": key[0],
                "repetition": key[1],
                "speaker": key[2],
                "baseline": baseline_value,
                "candidate": candidate_value,
                "difference": candidate_value - baseline_value
            })

        return pairs

    @staticmethod
    def get_sentence_differences(pairs):
        clusters = defaultdict(list)

        for pair in pairs:
            clusters[pair["test_id"]].append(
                pair["difference"]
            )

        return {
            test_id: float(np.mean(values))
            for test_id, values in clusters.items()
        }

    @classmethod
    def cluster_bootstrap(
        cls,
        pairs,
        iterations=10000,
        confidence_level=0.95,
        seed=42
    ):
        if iterations < 1:
            raise ValueError("iterations must be positive")

        if not 0 < confidence_level < 1:
            raise ValueError(
                "confidence_level must be between 0 and 1"
            )

        sentence_differences = cls.get_sentence_differences(
            pairs
        )

        sentence_means = np.asarray(
            list(sentence_differences.values()),
            dtype=float
        )

        cluster_count = len(sentence_means)

        if cluster_count < 2:
            return None

        rng = np.random.default_rng(seed)

        bootstrap_means = np.empty(
            iterations,
            dtype=float
        )

        for index in range(iterations):
            sampled = rng.choice(
                sentence_means,
                size=cluster_count,
                replace=True
            )

            bootstrap_means[index] = np.mean(sampled)

        alpha = 1 - confidence_level

        lower = np.quantile(
            bootstrap_means,
            alpha / 2
        )

        upper = np.quantile(
            bootstrap_means,
            1 - alpha / 2
        )

        return {
            "confidence_level": confidence_level,
            "lower": round(float(lower), 4),
            "upper": round(float(upper), 4),
            "bootstrap_iterations": iterations,
            "cluster_count": cluster_count,
            "resampling_unit": "sentence",
            "weighting": "equal_weight_per_sentence"
        }

    @staticmethod
    def calculate_effect_size(differences):
        values = np.asarray(differences, dtype=float)

        if not np.all(np.isfinite(values)):
            raise ValueError(
                "Effect size received non-finite values"
            )

        nonzero = values[values != 0]

        if len(nonzero) == 0:
            return {
                "matched_pairs": len(values),
                "nonzero_pairs": 0,
                "matched_pairs_rank_biserial": 0.0,
                "interpretation": "no_observed_difference"
            }

        ranks = rankdata(np.abs(nonzero))

        positive_rank_sum = float(
            np.sum(ranks[nonzero > 0])
        )

        negative_rank_sum = float(
            np.sum(ranks[nonzero < 0])
        )

        denominator = (
            positive_rank_sum + negative_rank_sum
        )

        rank_biserial = (
            positive_rank_sum - negative_rank_sum
        ) / denominator

        return {
            "matched_pairs": len(values),
            "nonzero_pairs": len(nonzero),
            "matched_pairs_rank_biserial": round(
                float(rank_biserial), 4
            ),
            "interpretation": (
                "positive favors baseline"
                if rank_biserial > 0
                else "negative favors candidate"
                if rank_biserial < 0
                else "no_directional_difference"
            )
        }

    @classmethod
    def validate_metric(
        cls,
        pairs,
        iterations=10000
    ):
        if not pairs:
            return {
                "status": "insufficient_data",
                "paired_observations": 0,
                "unique_sentences": 0
            }

        baseline = np.asarray(
            [pair["baseline"] for pair in pairs],
            dtype=float
        )

        candidate = np.asarray(
            [pair["candidate"] for pair in pairs],
            dtype=float
        )

        if (
            not np.all(np.isfinite(baseline))
            or not np.all(np.isfinite(candidate))
        ):
            raise ValueError(
                "Validation received non-finite metric values"
            )

        differences = candidate - baseline

        sentence_differences = cls.get_sentence_differences(
            pairs
        )

        cluster_differences = np.asarray(
            list(sentence_differences.values()),
            dtype=float
        )

        unique_sentences = len(cluster_differences)

        # Wilcoxon inference uses one observation per sentence.
        if unique_sentences < 2:
            p_value = None
            test_status = "insufficient_sentence_clusters"

        elif np.all(cluster_differences == 0):
            p_value = 1.0
            test_status = "all_sentence_differences_zero"

        else:
            try:
                test_result = wilcoxon(
                    cluster_differences,
                    alternative="two-sided",
                    zero_method="wilcox",
                    method="auto"
                )

                p_value = float(test_result.pvalue)
                test_status = "completed"

            except ValueError as error:
                p_value = None
                test_status = str(error)

        bootstrap = cls.cluster_bootstrap(
            pairs,
            iterations=iterations
        )

        effect_size = cls.calculate_effect_size(
            cluster_differences
        )

        sentence_weighted_difference = float(
            np.mean(cluster_differences)
        )

        return {
            "status": "success",
            "paired_observations": len(pairs),
            "unique_sentences": unique_sentences,

            # Each successful repetition contributes equally.
            "mean_baseline": round(
                float(np.mean(baseline)), 4
            ),
            "mean_candidate": round(
                float(np.mean(candidate)), 4
            ),
            "mean_difference": round(
                float(np.mean(differences)), 4
            ),
            "median_difference": round(
                float(np.median(differences)), 4
            ),

            # Each sentence contributes equally.
            "sentence_weighted_mean_difference": round(
                sentence_weighted_difference, 4
            ),
            "sentence_weighted_median_difference": round(
                float(np.median(cluster_differences)), 4
            ),

            "wilcoxon": {
                "status": test_status,
                "raw_p_value": p_value,
                "p_value": (
                    round(p_value, 8)
                    if p_value is not None else None
                ),
                "alpha": 0.05,
                "significant": (
                    p_value < 0.05
                    if p_value is not None else None
                ),
                "unit_of_analysis": "sentence"
            },

            "bootstrap": bootstrap,
            "effect_size": effect_size
        }

    @classmethod
    def analyze(
        cls,
        comparison_results,
        baseline_model="bulbul:v4-pro",
        candidate_model="bulbul:v4-flash",
        languages=None,
        iterations=10000
    ):
        if languages is None:
            languages = [
                "hi-IN",
                "ta-IN",
                "bn-IN",
                "en-IN"
            ]

        reports = []

        for language in languages:
            for metric in cls.METRICS:

                pairs = cls.build_pairs(
                    comparison_results,
                    baseline_model,
                    candidate_model,
                    language,
                    metric
                )

                result = cls.validate_metric(
                    pairs,
                    iterations=iterations
                )

                reports.append({
                    "language_code": language,
                    "baseline_model": baseline_model,
                    "candidate_model": candidate_model,
                    "metric": metric,
                    "results": result
                })

        return reports
