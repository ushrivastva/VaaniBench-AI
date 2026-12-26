
import time
from pathlib import Path

from backend.app.core.config import AUDIO_DIR
from backend.app.services.speech_service import SpeechService
from backend.app.services.transcription_service import TranscriptionService
from backend.app.services.audio_analysis import AudioAnalysisService
from backend.app.evaluation.evaluation_engine import EvaluationEngine
from backend.app.evaluation.dataset_registry import (
    get_all_datasets,
    get_dataset
)


class BenchmarkRunner:

    def __init__(self):
        self.speech_service = SpeechService()
        self.transcription_service = TranscriptionService()
        self.audio_analysis_service = AudioAnalysisService()
        self.evaluation_engine = EvaluationEngine()

    def run(
        self,
        dataset=None,
        model="bulbul:v4-pro",
        speaker="shubh_enhi_ads",
        language_code=None
    ) -> list:

        if dataset is None:
            if language_code:
                dataset = get_dataset(language_code)
            else:
                dataset = get_all_datasets()

        if not dataset:
            raise ValueError(
                f"No test cases found for language: {language_code}"
            )

        results = []

        for test_case in dataset:

            case_id = test_case["id"]
            reference_text = test_case["text"]
            language = test_case["language_code"]

            print(
                f"\nProcessing {case_id} ({language}) "
                f"with model={model}..."
            )

            benchmark_start = time.perf_counter()

            try:
                # 1. Generate speech
                speech = self.speech_service.generate_speech(
                    text=reference_text,
                    language_code=language,
                    model=model,
                    speaker=speaker
                )

                audio_filename = speech["filename"]
                audio_path = Path(AUDIO_DIR) / audio_filename

                # 2. Transcribe generated audio
                asr_start = time.perf_counter()

                transcription = self.transcription_service.transcribe_audio(
                    audio_path=str(audio_path),
                    language_code=language,
                    mode="transcribe"
                )

                asr_latency = round(
                    time.perf_counter() - asr_start, 4
                )

                # 3. Analyze generated audio
                audio_metrics = self.audio_analysis_service.analyze_audio(
                    audio_path=str(audio_path)
                )

                # 4. Evaluate transcript against reference
                hypothesis = transcription["transcript"]

                evaluation = self.evaluation_engine.evaluate(
                    reference=reference_text,
                    hypothesis=hypothesis
                )

                benchmark_latency = round(
                    time.perf_counter() - benchmark_start, 4
                )

                results.append({
                    "id": case_id,
                    "reference_text": reference_text,
                    "language_code": language,
                    "category": test_case["category"],
                    "difficulty": test_case["difficulty"],
                    "model": model,
                    "speaker": speaker,
                    "status": "completed",

                    "audio_filename": audio_filename,
                    "audio_path": str(audio_path),

                    "transcript": hypothesis,

                    "tts_latency_seconds": speech["latency_seconds"],
                    "asr_latency_seconds": asr_latency,
                    "benchmark_latency_seconds": benchmark_latency,

                    "audio_metrics": audio_metrics,

                    **evaluation
                })

                print(
                    f"Completed: {case_id} | "
                    f"WER: {evaluation.get('wer', {}).get('wer_percentage')}"
                )

            except Exception as error:

                benchmark_latency = round(
                    time.perf_counter() - benchmark_start, 4
                )

                print(f"Failed: {case_id} - {error}")

                results.append({
                    "id": case_id,
                    "reference_text": reference_text,
                    "language_code": language,
                    "category": test_case.get("category"),
                    "difficulty": test_case.get("difficulty"),
                    "model": model,
                    "speaker": speaker,
                    "status": "failed",
                    "benchmark_latency_seconds": benchmark_latency,
                    "error": str(error)
                })

        return results
