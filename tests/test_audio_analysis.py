
import numpy as np
import pytest
import soundfile as sf

from backend.app.services.audio_analysis import AudioAnalysisService


@pytest.fixture
def audio_file(tmp_path):
    sample_rate = 22050
    duration = 2.0

    time = np.linspace(
        0,
        duration,
        int(sample_rate * duration),
        endpoint=False
    )

    audio = 0.5 * np.sin(2 * np.pi * 440 * time)

    path = tmp_path / "test_audio.wav"

    sf.write(path, audio, sample_rate)

    return path


def test_audio_analysis_returns_expected_metrics(audio_file):
    service = AudioAnalysisService()

    result = service.analyze_audio(str(audio_file))

    assert isinstance(result, dict)

    assert result["duration_seconds"] == pytest.approx(2.0, abs=0.01)
    assert result["sample_rate"] == 22050
    assert result["channels"] == 1
    assert result["file_size_bytes"] > 0

    assert 0 < result["rms_amplitude"] < 1
    assert result["rms_dbfs"] < 0
    assert 0 < result["peak_amplitude"] <= 1

    assert 0 <= result["silence_ratio"] <= 1
    assert 0 <= result["clipping_ratio"] <= 1

    assert result["clipping_ratio"] == 0.0


def test_audio_analysis_rejects_missing_file(tmp_path):
    service = AudioAnalysisService()

    missing_file = tmp_path / "missing.wav"

    with pytest.raises(FileNotFoundError):
        service.analyze_audio(str(missing_file))


def test_audio_analysis_rejects_empty_file(tmp_path):
    service = AudioAnalysisService()

    empty_file = tmp_path / "empty.wav"
    empty_file.write_bytes(b"")

    with pytest.raises(Exception):
        service.analyze_audio(str(empty_file))

