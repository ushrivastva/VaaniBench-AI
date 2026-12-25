
from pathlib import Path

from backend.app.services.audio_analysis import AudioAnalysisService

BASE_DIR = Path(__file__).resolve().parent

audio_path = (
    BASE_DIR
    / "storage"
    / "audio"
    / "067c87d5081b4dccb4ffd6ea6bb70cd3.wav"
)

service = AudioAnalysisService()

result = service.analyze_audio(str(audio_path))

print("\n===== VAANIBENCH AUDIO ANALYSIS =====")

for metric, value in result.items():
    print(f"{metric}: {value}")
