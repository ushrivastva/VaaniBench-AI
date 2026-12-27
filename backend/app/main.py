from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api import speech
from backend.app.api import dashboard

BASE_DIR = Path(__file__).resolve().parents[1]
AUDIO_DIR = BASE_DIR / "storage" / "audio"

AUDIO_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(
    title="VaaniBench AI",
    description="Multilingual AI Speech Evaluation Platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    speech.router,
    prefix="/api/speech",
    tags=["Speech Generation"]
)

app.include_router(
    dashboard.router,
    prefix="/api/dashboard",
    tags=["Dashboard"]
)

app.mount(
    "/audio",
    StaticFiles(directory=str(AUDIO_DIR)),
    name="audio"
)

@app.get("/")
def root():
    return {
        "message": "Welcome to VaaniBench AI"
    }

@app.get("/health")
def health():
    return {"status": "healthy"}