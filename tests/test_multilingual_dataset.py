
from backend.app.evaluation.datasets.indian.hindi import HINDI_TEST_DATASET
from backend.app.evaluation.datasets.indian.tamil import TAMIL_TEST_DATASET
from backend.app.evaluation.datasets.indian.bengali import BENGALI_TEST_DATASET
from backend.app.evaluation.datasets.international.english import ENGLISH_TEST_DATASET

datasets = {
    "Hindi": HINDI_TEST_DATASET,
    "Tamil": TAMIL_TEST_DATASET,
    "Bengali": BENGALI_TEST_DATASET,
    "English": ENGLISH_TEST_DATASET
}

print("\n===== VAANIBENCH MULTILINGUAL DATASET TEST =====")

total = 0

for language, dataset in datasets.items():
    print(f"\nLanguage: {language}")
    print("Language code:", dataset[0]["language_code"])
    print("Test cases:", len(dataset))

    total += len(dataset)

    for case in dataset:
        print(case["id"], "|", case["text"])

print("\nTotal languages:", len(datasets))
print("Total test cases:", total)
print("\nAll multilingual datasets loaded successfully!")
