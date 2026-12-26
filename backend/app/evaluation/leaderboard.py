import json
from pathlib import Path

import math
from collections import defaultdict
from statistics import mean, median


class Leaderboard:

    @staticmethod
    def _valid_number(value):
        return (
            isinstance(value, (int, float))
            and not isinstance(value, bool)
            and math.isfinite(value)
        )

    @classmethod
    def _extract_values(cls, results, metric):
        values = []

        for result in results:
            value = result.get(metric)

            if cls._valid_number(value):
                values.append(float(value))

        return values

    @classmethod
    def _extract_nested_values(cls, results, parent, child):
        values = []

        for result in results:
            data = result.get(parent)

            if not isinstance(data, dict):
                continue

            value = data.get(child)

            if cls._valid_number(value):
                values.append(float(value))

        return values

    @classmethod
    def _statistics(cls, values):
        if not values:
            return {
                "count": 0,
                "mean": None,
                "median": None,
                "min": None,
                "max": None
            }

        return {
            "count": len(values),
            "mean": round(mean(values), 4),
            "median": round(median(values), 4),
            "min": round(min(values), 4),
            "max": round(max(values), 4)
        }

    @classmethod
    def _get_language_results(
        cls,
        comparison_results,
        language_code=None
    ):
        rows = []

        for comparison in comparison_results:

            if comparison.get("status") == "failed":
                continue

            grouped = defaultdict(list)

            for result in comparison.get("results", []):

                if result.get("status") != "completed":
                    continue

                language = result.get("language_code")

                if language:
                    grouped[language].append(result)

            for language, results in grouped.items():

                if language_code and language != language_code:
                    continue

                wer = cls._extract_nested_values(
                    results, "wer", "wer_percentage"
                )

                cer = cls._extract_nested_values(
                    results, "cer", "cer_percentage"
                )

                tts = cls._extract_values(
                    results, "tts_latency_seconds"
                )

                asr = cls._extract_values(
                    results, "asr_latency_seconds"
                )

                duration = cls._extract_nested_values(
                    results, "audio_metrics", "duration_seconds"
                )

                rms_dbfs = cls._extract_nested_values(
                    results, "audio_metrics", "rms_dbfs"
                )

                clipping = cls._extract_nested_values(
                    results, "audio_metrics", "clipping_ratio"
                )

                silence = cls._extract_nested_values(
                    results, "audio_metrics", "silence_ratio"
                )

                rows.append({
                    "model": comparison.get("model"),
                    "speaker": comparison.get("speaker"),
                    "language_code": language,

                    "completed_tests": len(results),

                    "wer_count": len(wer),
                    "cer_count": len(cer),

                    "average_wer": (
                        round(mean(wer), 4) if wer else None
                    ),
                    "average_cer": (
                        round(mean(cer), 4) if cer else None
                    ),

                    "tts_mean": (
                        round(mean(tts), 4) if tts else None
                    ),
                    "tts_median": (
                        round(median(tts), 4) if tts else None
                    ),

                    "asr_mean": (
                        round(mean(asr), 4) if asr else None
                    ),
                    "asr_median": (
                        round(median(asr), 4) if asr else None
                    ),

                    "audio_duration_mean": (
                        round(mean(duration), 4) if duration else None
                    ),
                    "rms_dbfs_mean": (
                        round(mean(rms_dbfs), 4) if rms_dbfs else None
                    ),
                    "clipping_ratio_mean": (
                        round(mean(clipping), 6) if clipping else None
                    ),
                    "silence_ratio_mean": (
                        round(mean(silence), 6) if silence else None
                    )
                })

        return rows

    @classmethod
    def _rank(cls, comparison_results, metric, language_code=None):
        rows = cls._get_language_results(
            comparison_results,
            language_code
        )

        return sorted(
            [
                row for row in rows
                if cls._valid_number(row.get(metric))
            ],
            key=lambda row: (
                row[metric],
                row["model"] or "",
                row["language_code"]
            )
        )

    @classmethod
    def rank_by_tts_latency(cls, comparison_results, language_code=None):
        return cls._rank(
            comparison_results, "tts_median", language_code
        )

    @classmethod
    def rank_by_asr_latency(cls, comparison_results, language_code=None):
        return cls._rank(
            comparison_results, "asr_median", language_code
        )

    @classmethod
    def rank_by_wer(cls, comparison_results, language_code=None):
        return cls._rank(
            comparison_results, "average_wer", language_code
        )

    @classmethod
    def rank_by_cer(cls, comparison_results, language_code=None):
        return cls._rank(
            comparison_results, "average_cer", language_code
        )

    @staticmethod
    def display_leaderboard(results, title, metric):

        print(f"\n===== {title} =====")

        if not results:
            print("No successful benchmark results.")
            return

        metric_labels = {
            "tts_median": ("tts_median", "seconds"),
            "asr_median": ("asr_median", "seconds"),
            "average_wer": ("average_wer", "%"),
            "average_cer": ("average_cer", "%"),
        }

        if metric not in metric_labels:
            raise ValueError(f"Unsupported metric: {metric}")

        field, unit = metric_labels[metric]

        for rank, result in enumerate(results, start=1):

            print(
                f"{rank}. {result['model']} | "
                f"{result['speaker']} | "
                f"{result['language_code']} | "
                f"{result[field]} {unit} | "
                f"Tests: {result['completed_tests']} | "
                f"Valid metric observations: "
                f"{result.get('wer_count') if metric == 'average_wer' else result.get('cer_count') if metric == 'average_cer' else result['completed_tests']}"
            )

    @classmethod
    def display_all(cls, comparison_results):

        rankings = [
            ("TTS LATENCY", cls.rank_by_tts_latency, "tts_median"),
            ("ASR LATENCY", cls.rank_by_asr_latency, "asr_median"),
            ("WORD ERROR RATE", cls.rank_by_wer, "average_wer"),
            ("CHARACTER ERROR RATE", cls.rank_by_cer, "average_cer")
        ]

        for title, ranking_function, metric in rankings:

            results = ranking_function(comparison_results)

            cls.display_leaderboard(
                results,
                title,
                metric
            )

        print("\n===== LANGUAGE PERFORMANCE DETAILS =====")

        rows = cls._get_language_results(comparison_results)

        for row in rows:
            print(
                f"\n{row['model']} | {row['language_code']}"
            )

            print(
                f"WER: {row['average_wer']}% "
                f"({row['wer_count']} observations)"
            )

            print(
                f"CER: {row['average_cer']}% "
                f"({row['cer_count']} observations)"
            )

            print(
                f"TTS mean/median: "
                f"{row['tts_mean']} / {row['tts_median']} seconds"
            )

            print(
                f"ASR mean/median: "
                f"{row['asr_mean']} / {row['asr_median']} seconds"
            )

            print(
                f"Audio RMS: {row['rms_dbfs_mean']} dBFS | "
                f"Clipping: {row['clipping_ratio_mean']} | "
                f"Silence: {row['silence_ratio_mean']}"
            )

def main():

    report_path = (
        Path(__file__).resolve().parents[2]
        / "storage"
        / "benchmarks"
        / "v4_pro_vs_v4_flash_multilingual_latest.json"
    )

    print("\n===== VAANIBENCH LEADERBOARD =====")
    print(f"Loading report: {report_path}")

    if not report_path.exists():
        print("Benchmark report not found.")
        return

    with open(report_path, "r", encoding="utf-8") as file:
        report = json.load(file)

    comparison_results = report.get("comparison_results", [])

    if not comparison_results:
        print("No comparison results found.")
        return

    print("\nReport loaded successfully.")

    Leaderboard.display_all(comparison_results)


if __name__ == "__main__":
    main()