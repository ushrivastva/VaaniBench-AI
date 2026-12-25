from pathlib import Path

import numpy as np
import soundfile as sf   # type: ignore

class AudioAnalysisService:

    def analyze_audio(self, audio_path: str) -> dict:

        path = Path(audio_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Audio file not found: {path}"
            )

        audio, sample_rate = sf.read(
            str(path),
            dtype="float32",
            always_2d=True
        )

        if audio.size == 0:
            raise ValueError("Audio file is empty")

        duration = len(audio) / sample_rate   # ----> Basic audio information
        channels = audio.shape[1]

        mono = np.mean(audio, axis=1)  # ---> It's for, Convert to mono for signal measurements

        rms = float(np.sqrt(np.mean(mono ** 2))) #------> It's for, Calculate RMS loudness 

        peak = float(np.max(np.abs(mono)))   # --> It's for, Calculate peak amplitude

        # ------------------ It's use for to calculate RMS in decibels
        rms_db = (
            float(20 * np.log10(rms))
            if rms > 0 else -100.0
        )

        silence_threshold = 10 ** (-50 / 20) # -----> It's for, Calculate silence ratio

        silence_ratio = float(
            np.mean(np.abs(mono) < silence_threshold)
        )

        # --- Now we calculating clipping ratio
        clipping_ratio = float(
            np.mean(np.abs(audio) >= 0.999)
        )

        # ---> File size
        file_size = path.stat().st_size

        return {
            "duration_seconds": round(duration, 3),
            "sample_rate": int(sample_rate),
            "channels": int(channels),
            "file_size_bytes": int(file_size),
            "rms_amplitude": round(rms, 6),
            "rms_dbfs": round(rms_db, 2),
            "peak_amplitude": round(peak, 6),
            "silence_ratio": round(silence_ratio, 4),
            "clipping_ratio": round(clipping_ratio, 4)
        }
