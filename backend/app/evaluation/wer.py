import re
import unicodedata

def normalize_text(text: str) -> str:
    """Normalize text before evaluation."""

    text = unicodedata.normalize("NFC", text)
    text = text.casefold()

    # Keep letters, marks (matras, virama) and numbers. \w drops Indic marks.
    text = "".join(
        c for c in text
        if c.isspace() or unicodedata.category(c)[0] in "LMN"
    )

    text = re.sub(r"\s+", " ", text).strip()  # ---> It normalize whitespace

    return text


def calculate_wer(reference: str, hypothesis: str) -> dict:
    """
    Calculate Word Error Rate using edit distance.

    reference: Original expected text
    hypothesis: ASR recognized text
    """

    ref_words = normalize_text(reference).split()
    hyp_words = normalize_text(hypothesis).split()

    if not ref_words:
        raise ValueError("Reference text cannot be empty")

    rows = len(ref_words) + 1
    cols = len(hyp_words) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        dp[i][0] = i

    for j in range(cols):
        dp[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):

            if ref_words[i - 1] == hyp_words[j - 1]:
                cost = 0
            else:
                cost = 1

            dp[i][j] = min(
                dp[i - 1][j] + 1,       #---> Deletion
                dp[i][j - 1] + 1,      #---> Insertion
                dp[i - 1][j - 1] + cost
            )

    errors = dp[-1][-1]

    return {
        "wer": round(errors / len(ref_words), 4),
        "wer_percentage": round(
            errors / len(ref_words) * 100, 2
        ),
        "total_words": len(ref_words),
        "total_errors": errors
    }