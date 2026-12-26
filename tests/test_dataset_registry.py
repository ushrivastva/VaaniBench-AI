
from backend.app.evaluation.test_dataset import (
    HINDI_TEST_DATASET
)


def test_hindi_dataset_is_not_empty():

    assert len(HINDI_TEST_DATASET) > 0


def test_hindi_dataset_has_required_fields():

    required_fields = {
        "id",
        "text",
        "language_code",
        "category",
        "difficulty"
    }

    for item in HINDI_TEST_DATASET:
        assert required_fields.issubset(item.keys())


def test_hindi_dataset_has_unique_ids():

    ids = [
        item["id"]
        for item in HINDI_TEST_DATASET
    ]

    assert len(ids) == len(set(ids))


def test_hindi_dataset_uses_correct_language():

    for item in HINDI_TEST_DATASET:
        assert item["language_code"] == "hi-IN"
