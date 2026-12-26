
from backend.app.evaluation.test_dataset import (
    HINDI_TEST_DATASET,
    ENGLISH_TEST_DATASET,
    TAMIL_TEST_DATASET,
    BENGALI_TEST_DATASET,
)


DATASET_REGISTRY = {
    "hi-IN": HINDI_TEST_DATASET,
    "en-IN": ENGLISH_TEST_DATASET,
    "ta-IN": TAMIL_TEST_DATASET,
    "bn-IN": BENGALI_TEST_DATASET,
}


def get_all_datasets() -> list:
    """Return all multilingual test cases."""
    return [
        test_case
        for dataset in DATASET_REGISTRY.values()
        for test_case in dataset
    ]


def get_dataset(language_code: str) -> list:
    """Return test cases for a specific language."""
    return DATASET_REGISTRY.get(language_code, [])
