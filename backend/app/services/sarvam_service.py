from pathlib import Path

from sarvamai import SarvamAI
from sarvamai.play import save

from backend.app.core.config import SARVAM_API_KEY, AUDIO_DIR

class SarvamService:

    def __init__(self):
        self.client = SarvamAI(
            api_subscription_key=SARVAM_API_KEY
        )

    def generate_speech(
            self, 
            text: str,
            language_code: str = "hi-IN",
            model: str = "bulbul:v4-pro",
            speaker: str = "shubh_enhi_ads",
            output_filename: str = "generated_audio.wav"
    ):

        response = self.client.text_to_speech.convert(
            text=text,
            language_code=language_code,
            model=model,
            speaker=speaker
        )

        filename = Path(output_filename).name

        if not filename.endswith(".wav"):
            raise ValueError("Output filename must end with .wav")
        
        output_path = AUDIO_DIR / filename
        save(response, str(output_path))

        return {
            "filename": filename,
            "audio_path": str(output_path)
        }