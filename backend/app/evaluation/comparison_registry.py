
MODEL_REGISTRY = {
    "bulbul:v4-pro": {
        "display_name": "Bulbul V4 Pro",
        "speakers": ["shubh_enhi_ads"],
        "verification": "project_tested",
        "priority": 1
    },
    "bulbul:v4-flash": {
        "display_name": "Bulbul V4 Flash",
        "speakers": ["shubh_enhi_ads"],
        "verification": "project_tested",
        "priority": 2
    },
    "bulbul:v3": {
        "display_name": "Bulbul V3",
        "speakers": ["shubh", "priya", "mani"],
        "verification": "documented",
        "priority": 3
    }
}

SUPPORTED_LANGUAGES = [
    "hi-IN",
    "ta-IN",
    "bn-IN",
    "en-IN"
]


def get_available_models() -> list:
    return [
        {
            "model": model_id,
            "display_name": config["display_name"],
            "verification": config["verification"],
            "speakers": config["speakers"],
            "priority": config["priority"]
        }
        for model_id, config in MODEL_REGISTRY.items()
    ]


def get_available_speakers(model: str) -> list:
    config = MODEL_REGISTRY.get(model)

    if config is None:
        raise ValueError(f"Unsupported model: {model}")

    return config["speakers"]


def validate_model_speaker(model: str, speaker: str) -> bool:
    available_speakers = get_available_speakers(model)

    if speaker not in available_speakers:
        raise ValueError(
            f"Speaker '{speaker}' is not registered for "
            f"model '{model}'. Available speakers: "
            f"{available_speakers}"
        )

    return True


def validate_language(language_code: str) -> bool:
    if language_code not in SUPPORTED_LANGUAGES:
        raise ValueError(
            f"Unsupported benchmark language: {language_code}"
        )

    return True
