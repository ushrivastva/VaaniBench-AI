import time
import uuid

from backend.app.services.sarvam_service import SarvamService

class SpeechService:

    def __init__(self):
        self.sarvam_service = SarvamService()

    def generate_speech(
            self,
            text: str,
            language_code: str = "hi-IN",
            model: str = "bulbul:v4-pro",
            speaker: str = "shubh_enhi_ads"
    ):

        if not text or not text.strip():
            raise ValueError("Text cannot be empty")

        start_time = time.perf_counter()

        filename = f"{uuid.uuid4().hex}.wav"

        result = self.sarvam_service.generate_speech(
            text=text,
            language_code=language_code,
            model=model,
            speaker=speaker,
            output_filename=filename
        )

        latency = round(
            time.perf_counter() - start_time, 3
        )

        return {
            "filename": filename,
            "audio_url": f"/audio/{filename}",
            "latency_seconds": latency
        }