from pathlib import Path

from backend.app.services.transcription_service import (
    TranscriptionService
)

BASE_DIR = Path(__file__).resolve().parent

audio_path = (
    BASE_DIR
    / "storage"
    / "audio"
    / "067c87d5081b4dccb4ffd6ea6bb70cd3.wav"
)

service = TranscriptionService()

result = service.transcribe_audio(
    audio_path=str(audio_path),
    language_code="hi-IN",
    mode="transcribe"
)

print("\n===== VAANIBENCH SAARAS ASR =====")

for key, value in result.items():
    print(f"{key}: {value}")