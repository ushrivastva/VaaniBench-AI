from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.speech_service import SpeechService

router = APIRouter()

speech_service = SpeechService()

class SpeechRequest(BaseModel):
    text: str
    language_code: str = "hi-IN"
    model: str = "bulbul:v4-pro"
    speaker: str = "shubh_enhi_ads"

@router.post("/generate")
def generate_speech(request: SpeechRequest):

    try:
        result = speech_service.generate_speech(
            text=request.text,
            language_code=request.language_code,
            model=request.model,
            speaker=request.speaker
        )

        return {
            "success": True,
            "message": "Speech generated successfully",
            "data": result
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        raise HTTPException(
            status_code=500,
            detail="Speech generation failed. Check backend logs."
        )