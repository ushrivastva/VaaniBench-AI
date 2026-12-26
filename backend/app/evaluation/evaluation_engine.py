
import re
import unicodedata

from backend.app.evaluation.wer import calculate_wer
from backend.app.evaluation.cer import calculate_cer


class EvaluationEngine:

    @staticmethod
    def normalize_text(text: str) -> str:
        """
        Normalize text before WER/CER evaluation.
        Preserves the original text separately.
        """
        if not text:
            return ""

        # Normalize Unicode representation
        text = unicodedata.normalize("NFC", text)

        # Case-insensitive evaluation
        text = text.casefold()

        # Remove punctuation and symbols
        text = "".join(
            char for char in text
            if not unicodedata.category(char).startswith(("P", "S"))
        )

        # Normalize whitespace
        text = re.sub(r"\s+", " ", text).strip()

        return text

    def evaluate(
        self,
        reference: str,
        hypothesis: str
    ) -> dict:

        normalized_reference = self.normalize_text(reference)
        normalized_hypothesis = self.normalize_text(hypothesis)

        wer_result = calculate_wer(
            normalized_reference,
            normalized_hypothesis
        )

        cer_result = calculate_cer(
            normalized_reference,
            normalized_hypothesis
        )

        return {
            "wer": wer_result,
            "cer": cer_result,
            "reference_text": reference,
            "recognized_text": hypothesis,
            "normalized_reference": normalized_reference,
            "normalized_hypothesis": normalized_hypothesis
        }
