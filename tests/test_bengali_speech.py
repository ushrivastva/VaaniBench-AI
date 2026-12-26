
from pathlib import Path

from backend.app.services.speech_service import SpeechService
from backend.app.services.transcription_service import TranscriptionService
from backend.app.core.config import AUDIO_DIR

text = "আজ আবহাওয়া খুব সুন্দর এবং আকাশ পরিষ্কার."
language_code = "bn-IN"

print("\n===== VAANIBENCH BENGALI SPEECH TEST =====")

speech_service = SpeechService()
transcription_service = TranscriptionService()

try:
    print("\nGenerating Bengali speech...")

    speech = speech_service.generate_speech(
        text=text,
        language_code=language_code,
        model="bulbul:v4-flash",
        speaker="shubh_enhi_ads"
    )

    audio_path = Path(AUDIO_DIR) / speech["filename"]

    print("Audio generated:", audio_path)
    print("TTS latency:", speech["latency_seconds"])

    print("\nTranscribing Bengali audio...")

    transcription = transcription_service.transcribe_audio(
        audio_path=str(audio_path),
        language_code=language_code,
        mode="transcribe"
    )

    print("\n===== RESULTS =====")
    print("Reference:", text)
    print("Recognized:", transcription["transcript"])
    print("Detected language:", transcription["language_code"])

except Exception as error:
    print("\nBengali test failed:", error)
