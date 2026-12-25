from pathlib import Path

from sarvamai import SarvamAI

from backend.app.core.config import SARVAM_API_KEY

class TranscriptionService:

    def __init__(self):
        self.client = SarvamAI(
            api_subscription_key=SARVAM_API_KEY
        )

    def transcribe_audio(
            self,
            audio_path: str,
            language_code: str | None = None,
            mode: str = "transcribe"
    ) -> dict:

        path = Path(audio_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {path}"
            )

        if path.stat().st_size == 0:
            raise ValueError("Audio file is empty")

        if mode not in {
            "transcribe",
            "translate",
            "verbatim",
            "translit",
            "codemix"
        }:
            raise ValueError("Invalid transcription mode")


        with path.open("rb") as audio_file:

            kwargs = {
                "file": audio_file,
                "model": "saaras:v4",
                "mode": mode
            }

            if language_code:
                kwargs["language_code"] = language_code

            response = self.client.speech_to_text.transcribe(
                **kwargs
            )

        return {
            "transcript": response.transcript,
            "language_code": getattr(
                response, "language_code", language_code
            ),
            "model": "saaras:v4",
            "mode": mode
        }