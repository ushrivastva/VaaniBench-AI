
def holm_bonferroni(reports, alpha=0.05):
    """
    Apply Holm-Bonferroni correction to a family of
    hypothesis tests.

    Missing or invalid p-values are excluded.
    """

    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")

    valid = []

    for index, report in enumerate(reports):

        result = report.get("results", {})
        wilcoxon = result.get("wilcoxon", {})

        # Prefer unrounded p-values when available.
        p_value = wilcoxon.get(
            "raw_p_value",
            wilcoxon.get("p_value")
        )

        if p_value is None:
            continue

        if not isinstance(p_value, (int, float)):
            continue

        if not 0 <= p_value <= 1:
            continue

        valid.append({
            "index": index,
            "p_value": float(p_value)
        })

    valid.sort(key=lambda item: item["p_value"])

    total = len(valid)
    adjusted = {}

    # Holm step-down adjustment.
    previous = 0.0

    for rank, item in enumerate(valid):

        index = item["index"]

        adjusted_p = min(
            1.0,
            item["p_value"] * (total - rank)
        )

        adjusted_p = max(previous, adjusted_p)

        adjusted[index] = adjusted_p
        previous = adjusted_p

    output = []

    for index, report in enumerate(reports):

        result = report.get("results", {}).copy()
        wilcoxon = result.get("wilcoxon", {}).copy()

        if index in adjusted:

            adjusted_p = adjusted[index]

            wilcoxon["adjusted_p_value"] = round(
                adjusted_p, 8
            )

            wilcoxon["significant_after_correction"] = (
                adjusted_p < alpha
            )

        else:
            wilcoxon["adjusted_p_value"] = None
            wilcoxon["significant_after_correction"] = None

        result["wilcoxon"] = wilcoxon

        updated = report.copy()
        updated["results"] = result

        output.append(updated)

    return output
