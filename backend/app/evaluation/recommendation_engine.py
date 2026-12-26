
import math


class RecommendationEngine:

    DEFAULT_WEIGHTS = {
        "wer": 0.40,
        "cer": 0.30,
        "tts_latency": 0.20,
        "asr_latency": 0.10
    }

    DEFAULT_THRESHOLDS = {}

    METRICS = (
        "wer",
        "cer",
        "tts_latency",
        "asr_latency"
    )

    @staticmethod
    def _valid_number(value):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    @classmethod
    def normalize_lower_is_better(cls, values):

        valid = [
            value for value in values
            if cls._valid_number(value)
        ]

        if not valid:
            return {}

        minimum = min(valid)
        maximum = max(valid)

        scores = {}

        for index, value in enumerate(values):

            if not cls._valid_number(value):
                continue

            if maximum == minimum:
                scores[index] = 1.0
            else:
                scores[index] = (
                    (maximum - value) /
                    (maximum - minimum)
                )

        return scores

    @classmethod
    def build_statistical_evidence(
        cls,
        statistical_reports,
        language_code,
        models,
        alpha=0.05
    ):

        evidence = {}

        for report in statistical_reports:

            if report.get("language_code") != language_code:
                continue

            metric = report.get("metric")

            if metric not in cls.METRICS:
                continue

            baseline = report.get("baseline_model")
            candidate = report.get("candidate_model")

            if baseline not in models or candidate not in models:
                continue

            results = report.get("results", {})

            wilcoxon = results.get("wilcoxon", {})
            bootstrap = results.get("bootstrap") or {}
            effect = results.get("effect_size") or {}

            adjusted_p = wilcoxon.get("adjusted_p_value")
            raw_p = wilcoxon.get("raw_p_value")

            significant = (
                cls._valid_number(adjusted_p)
                and adjusted_p < alpha
                and wilcoxon.get(
                    "significant_after_correction",
                    True
                ) is not False
            )

            mean_difference = results.get(
                "sentence_weighted_mean_difference",
                results.get("mean_difference")
            )

            if not cls._valid_number(mean_difference):
                mean_difference = None

            if mean_difference is None or mean_difference == 0:
                direction = "no_observed_direction"
            elif mean_difference > 0:
                direction = "favors_baseline"
            else:
                direction = "favors_candidate"

            if significant:
                statistical_status = (
                    "significant_difference"
                )
            elif adjusted_p is not None:
                statistical_status = (
                    "no_significant_difference"
                )
            else:
                statistical_status = "insufficient_evidence"

            evidence[metric] = {
                "baseline_model": baseline,
                "candidate_model": candidate,
                "status": statistical_status,
                "direction": direction,
                "mean_difference": mean_difference,
                "raw_p_value": raw_p,
                "adjusted_p_value": adjusted_p,
                "alpha": alpha,
                "significant_after_correction": significant,
                "confidence_interval": {
                    "lower": bootstrap.get("lower"),
                    "upper": bootstrap.get("upper"),
                    "confidence_level": bootstrap.get(
                        "confidence_level"
                    )
                },
                "effect_size": effect.get(
                    "matched_pairs_rank_biserial"
                ),
                "effect_interpretation": effect.get(
                    "interpretation"
                ),
                "unique_sentences": results.get(
                    "unique_sentences"
                ),
                "paired_observations": results.get(
                    "paired_observations"
                )
            }

        return evidence

    @classmethod
    def recommend(
        cls,
        language_reports,
        language_code,
        weights=None,
        thresholds=None,
        tie_threshold=0.01,
        statistical_reports=None,
        alpha=0.05
    ):

        weights = (
            cls.DEFAULT_WEIGHTS.copy()
            if weights is None
            else weights.copy()
        )

        thresholds = (
            cls.DEFAULT_THRESHOLDS.copy()
            if thresholds is None
            else thresholds.copy()
        )

        if not weights:
            raise ValueError("At least one weight is required.")

        for metric, weight in weights.items():

            if metric not in cls.METRICS:
                raise ValueError(f"Unknown metric: {metric}")

            if (
                not cls._valid_number(weight)
                or weight < 0
            ):
                raise ValueError(
                    f"Invalid weight for {metric}"
                )

        if sum(weights.values()) <= 0:
            raise ValueError("Total weight must be positive.")

        if not 0 < alpha < 1:
            raise ValueError("alpha must be between 0 and 1.")

        reports = [
            report
            for report in language_reports
            if report.get("language_code") == language_code
        ]

        if not reports:
            return {
                "language_code": language_code,
                "status": "no_data",
                "recommendation": None,
                "performance_winner": None
            }

        models = [
            report["model"]
            for report in reports
        ]

        if len(models) != len(set(models)):
            raise ValueError(
                f"Duplicate model reports for {language_code}"
            )

        metric_values = {
            metric: []
            for metric in cls.METRICS
        }

        for report in reports:

            metrics = report.get("metrics", {})

            for metric in cls.METRICS:

                stat = metrics.get(metric, {})

                statistic = (
                    "mean"
                    if metric in ("wer", "cer")
                    else "median"
                )

                value = (
                    stat.get(statistic)
                    if isinstance(stat, dict)
                    else None
                )

                if not cls._valid_number(value):
                    value = None

                metric_values[metric].append(value)

        normalized = {
            metric: cls.normalize_lower_is_better(values)
            for metric, values in metric_values.items()
        }

        rankings = []

        for index, report in enumerate(reports):

            score = 0.0
            total_weight = 0.0

            raw_metrics = {
                metric: metric_values[metric][index]
                for metric in cls.METRICS
            }

            failed_thresholds = []

            for metric, limit in thresholds.items():

                if not cls._valid_number(limit):
                    raise ValueError(
                        f"Invalid threshold for {metric}"
                    )

                value = raw_metrics.get(metric)

                if value is None or value > limit:
                    failed_thresholds.append(metric)

            for metric, weight in weights.items():

                metric_score = normalized[metric].get(index)

                if metric_score is None:
                    continue

                score += metric_score * weight
                total_weight += weight

            if total_weight == 0:
                continue

            score = score / total_weight

            rankings.append({
                "model": report["model"],
                "speaker": report["speaker"],
                "score": round(score * 100, 2),
                "metrics": raw_metrics,
                "threshold_failures": failed_thresholds,
                "eligible": not failed_thresholds
            })

        eligible = [
            item for item in rankings
            if item["eligible"]
        ]

        rankings.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        if not eligible:

            status = "no_model_passed_quality_gates"
            performance_winner = None

        else:

            eligible.sort(
                key=lambda item: item["score"],
                reverse=True
            )

            performance_winner = eligible[0]

            if (
                len(eligible) > 1
                and performance_winner["score"]
                - eligible[1]["score"]
                <= tie_threshold * 100
            ):
                status = "tie"
                performance_winner = None

            else:
                status = "success"

        # Statistical evidence is independent of weighted ranking.
        statistical_evidence = cls.build_statistical_evidence(
            statistical_reports or [],
            language_code,
            models,
            alpha
        )

        reasons = []

        for metric in cls.METRICS:

            values = [
                (item["model"], item["metrics"][metric])
                for item in eligible
                if item["metrics"].get(metric) is not None
            ]

            if not values:
                continue

            best_value = min(
                value for _, value in values
            )

            best_models = [
                model
                for model, value in values
                if value == best_value
            ]

            reasons.append({
                "metric": metric,
                "best_value": best_value,
                "best_models": best_models
            })

        significant_metrics = [
            metric
            for metric, item in statistical_evidence.items()
            if item["significant_after_correction"]
        ]

        recommendation = (
            performance_winner
            if status == "success"
            else None
        )

        return {
            "language_code": language_code,
            "status": status,

            "performance_winner": performance_winner,
            "recommendation": recommendation,

            "ranking": rankings,
            "weights": weights,
            "thresholds": thresholds,

            "statistical_evidence": statistical_evidence,

            "statistical_summary": {
                "metrics_tested": len(statistical_evidence),
                "significant_metrics": significant_metrics,
                "significant_count": len(significant_metrics),
                "correction": "Holm-Bonferroni",
                "alpha": alpha
            },

            "reasons": reasons,

            "score_explanation": (
                "Relative weighted performance score. "
                "WER contributes 40%, CER 30%, "
                "TTS latency 20%, and ASR latency 10%. "
                "WER/CER use means; latency uses medians. "
                "Statistical evidence is reported separately "
                "and does not automatically change the ranking."
            )
        }
