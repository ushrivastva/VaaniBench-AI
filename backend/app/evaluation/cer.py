from backend.app.evaluation.wer import normalize_text

def calculate_cer(reference: str, hypothesis: str) -> dict:

    ref_chars = list(normalize_text(reference).replace(" ", ""))
    hyp_chars = list(normalize_text(hypothesis).replace(" ", ""))

    if not ref_chars:
        raise ValueError("Reference text cannot be empty")

    rows = len(ref_chars) + 1
    cols = len(hyp_chars) + 1

    dp = [[0] * cols for _ in range(rows)]

    for i in range(rows):
        dp[i][0] = i

    for j in range(cols):
        dp[0][j] = j

    for i in range(1, rows):
        for j in range(1, cols):

            cost = (
                0 if ref_chars[i - 1] == hyp_chars[j - 1]
                else 1
            )

            dp [i][j] = min(
                dp[i - 1][j] + 1,
                dp[i][j - 1] + 1,
                dp[i - 1][j -1] + cost                
            )

    errors = dp[-1][-1]

    return {
        "cer": round(errors / len(ref_chars), 4),
        "cer_percentage": round(
            errors / len(ref_chars) * 100, 2
        ),
        "total_characters": len(ref_chars),
        "total_errors": errors
    }