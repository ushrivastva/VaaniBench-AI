
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

import backend.app.services.transcription_service as transcription_module
from backend.app.services.transcription_service import TranscriptionService


@pytest.fixture
def audio_file(tmp_path):
    path = tmp_path / "test_audio.wav"

    # Non-empty test file; the service only checks and opens it.
    path.write_bytes(b"fake-audio-data")

    return path


@pytest.fixture
def mock_sarvam(monkeypatch):

    mock_client = Mock()

    mock_client.speech_to_text.transcribe.return_value = (
        SimpleNamespace(
            transcript="नमस्ते, आप कैसे हैं?",
            language_code="hi-IN"
        )
    )

    mock_constructor = Mock(return_value=mock_client)

    monkeypatch.setattr(
        transcription_module,
        "SarvamAI",
        mock_constructor
    )

    return mock_client, mock_constructor


def test_transcription_success(audio_file, mock_sarvam):

    mock_client, _ = mock_sarvam

    service = TranscriptionService()

    result = service.transcribe_audio(
        audio_path=str(audio_file),
        language_code="hi-IN",
        mode="transcribe"
    )

    assert result["transcript"] == "नमस्ते, आप कैसे हैं?"
    assert result["language_code"] == "hi-IN"
    assert result["model"] == "saaras:v4"
    assert result["mode"] == "transcribe"

    mock_client.speech_to_text.transcribe.assert_called_once()

    kwargs = (
        mock_client.speech_to_text.transcribe.call_args.kwargs
    )

    assert kwargs["model"] == "saaras:v4"
    assert kwargs["mode"] == "transcribe"
    assert kwargs["language_code"] == "hi-IN"
    assert kwargs["file"].closed


def test_transcription_without_language_code(
    audio_file,
    mock_sarvam
):

    mock_client, _ = mock_sarvam

    service = TranscriptionService()

    result = service.transcribe_audio(
        audio_path=str(audio_file)
    )

    assert result["transcript"] == "नमस्ते, आप कैसे हैं?"

    kwargs = (
        mock_client.speech_to_text.transcribe.call_args.kwargs
    )

    assert "language_code" not in kwargs


def test_missing_audio_file_raises_error(
    tmp_path,
    mock_sarvam
):

    service = TranscriptionService()

    missing_file = tmp_path / "missing.wav"

    with pytest.raises(FileNotFoundError):
        service.transcribe_audio(
            audio_path=str(missing_file)
        )


def test_empty_audio_file_raises_error(
    tmp_path,
    mock_sarvam
):

    service = TranscriptionService()

    empty_file = tmp_path / "empty.wav"
    empty_file.write_bytes(b"")

    with pytest.raises(ValueError, match="Audio file is empty"):
        service.transcribe_audio(
            audio_path=str(empty_file)
        )


def test_invalid_transcription_mode_raises_error(
    audio_file,
    mock_sarvam
):

    service = TranscriptionService()

    with pytest.raises(ValueError, match="Invalid transcription mode"):
        service.transcribe_audio(
            audio_path=str(audio_file),
            mode="invalid_mode"
        )


def test_api_response_language_fallback(
    audio_file,
    monkeypatch
):

    mock_client = Mock()

    mock_client.speech_to_text.transcribe.return_value = (
        SimpleNamespace(
            transcript="Hello, how are you?"
        )
    )

    monkeypatch.setattr(
        transcription_module,
        "SarvamAI",
        Mock(return_value=mock_client)
    )

    service = TranscriptionService()

    result = service.transcribe_audio(
        audio_path=str(audio_file),
        language_code="en-IN"
    )

    assert result["language_code"] == "en-IN"
