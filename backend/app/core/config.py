import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
ENV_FILE = BACKEND_DIR / ".env"

load_dotenv(ENV_FILE)

SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")

if not SARVAM_API_KEY:
    raise ValueError(
        f"SARVAM_API_KEY not found. check: {ENV_FILE}"
    )

STORAGE_DIR = BACKEND_DIR / "storage"
AUDIO_DIR = STORAGE_DIR / "audio"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)