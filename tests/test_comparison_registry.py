
import pytest

from backend.app.evaluation.comparison_registry import (
    MODEL_REGISTRY,
    SUPPORTED_LANGUAGES,
    get_available_models,
    get_available_speakers,
    validate_model_speaker,
    validate_language,
)


def test_model_registry_contains_expected_models():
    assert list(MODEL_REGISTRY) == [
        "bulbul:v4-pro",
        "bulbul:v4-flash",
        "bulbul:v3",
    ]


def test_model_registry_has_required_fields():
    for config in MODEL_REGISTRY.values():
        assert "display_name" in config
        assert "speakers" in config
        assert "verification" in config
        assert "priority" in config


def test_model_priorities_are_unique():
    priorities = [
        config["priority"]
        for config in MODEL_REGISTRY.values()
    ]

    assert len(priorities) == len(set(priorities))


def test_get_available_models_returns_all_models():
    models = get_available_models()

    assert len(models) == len(MODEL_REGISTRY)


def test_get_available_models_contains_expected_fields():
    models = get_available_models()

    for model in models:
        assert set(model) == {
            "model",
            "display_name",
            "verification",
            "speakers",
            "priority",
        }


def test_get_available_models_preserves_registry_order():
    models = get_available_models()

    assert [item["model"] for item in models] == list(
        MODEL_REGISTRY
    )


@pytest.mark.parametrize(
    "model,expected_speakers",
    [
        ("bulbul:v4-pro", ["shubh_enhi_ads"]),
        ("bulbul:v4-flash", ["shubh_enhi_ads"]),
        ("bulbul:v3", ["shubh", "priya", "mani"]),
    ],
)
def test_get_available_speakers(model, expected_speakers):
    assert get_available_speakers(model) == expected_speakers


@pytest.mark.parametrize(
    "model",
    [
        "unknown:model",
        "",
        "bulbul:v4",
        "BULBUL:V4-PRO",
    ],
)
def test_get_available_speakers_rejects_unsupported_models(model):
    with pytest.raises(ValueError, match="Unsupported model"):
        get_available_speakers(model)


@pytest.mark.parametrize(
    "model,speaker",
    [
        ("bulbul:v4-pro", "shubh_enhi_ads"),
        ("bulbul:v4-flash", "shubh_enhi_ads"),
        ("bulbul:v3", "shubh"),
        ("bulbul:v3", "priya"),
        ("bulbul:v3", "mani"),
    ],
)
def test_validate_model_speaker_accepts_registered_speakers(
    model, speaker
):
    assert validate_model_speaker(model, speaker) is True


@pytest.mark.parametrize(
    "model,speaker",
    [
        ("bulbul:v4-pro", "priya"),
        ("bulbul:v4-flash", "simran_enhi_customer"),
        ("bulbul:v3", "shubh_enhi_ads"),
        ("bulbul:v3", "unknown"),
        ("bulbul:v3", ""),
    ],
)
def test_validate_model_speaker_rejects_unregistered_speakers(
    model, speaker
):
    with pytest.raises(ValueError, match="not registered"):
        validate_model_speaker(model, speaker)


def test_validate_model_speaker_error_contains_available_speakers():
    with pytest.raises(ValueError) as exc_info:
        validate_model_speaker("bulbul:v4-pro", "priya")

    message = str(exc_info.value)

    assert "priya" in message
    assert "bulbul:v4-pro" in message
    assert "shubh_enhi_ads" in message


def test_supported_languages_contains_expected_languages():
    assert SUPPORTED_LANGUAGES == [
        "hi-IN",
        "ta-IN",
        "bn-IN",
        "en-IN",
    ]


@pytest.mark.parametrize(
    "language",
    ["hi-IN", "ta-IN", "bn-IN", "en-IN"],
)
def test_validate_language_accepts_supported_languages(language):
    assert validate_language(language) is True


@pytest.mark.parametrize(
    "language",
    [
        "fr-FR",
        "en-US",
        "HI-IN",
        "",
        "Hindi",
        None,
    ],
)
def test_validate_language_rejects_unsupported_languages(language):
    with pytest.raises(
        ValueError,
        match="Unsupported benchmark language",
    ):
        validate_language(language)
