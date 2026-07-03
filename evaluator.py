"""
evaluator.py
------------
Computes evaluation metrics comparing RAG vs Direct LLM output.
All metrics are automatic (no manual scoring needed).
"""

import re


# ─────────────────────────────────────────────────────────────
#  Metric 1 — Requirement Coverage
#  How many keywords from the requirement appear in the test cases?
# ─────────────────────────────────────────────────────────────

def compute_coverage(requirement: str, test_cases: list[dict]) -> float:
    """
    Requirement coverage = fraction of requirement keywords
    that appear in any of the generated test cases.
    """
    # Extract meaningful words from the requirement (ignore stopwords)
    stopwords = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been",
        "to", "of", "and", "or", "in", "on", "at", "for", "with",
        "should", "must", "can", "will", "that", "this", "have", "has",
        "it", "its", "by", "as", "from", "up", "not", "but", "if"
    }
    req_words = set(
        w.lower() for w in re.findall(r"\b\w+\b", requirement)
        if w.lower() not in stopwords and len(w) > 2
    )

    if not req_words:
        return 0.0

    # Combine all test case text
    tc_text = " ".join([
        f"{tc.get('title','')} {tc.get('preconditions','')} "
        f"{' '.join(tc.get('steps', []))} {tc.get('expected_result','')}"
        for tc in test_cases
    ]).lower()

    covered = sum(1 for w in req_words if w in tc_text)
    return round(covered / len(req_words) * 100, 1)


# ─────────────────────────────────────────────────────────────
#  Metric 2 — Type Diversity
#  Did the model generate all 3 required test types?
# ─────────────────────────────────────────────────────────────

def compute_type_diversity(test_cases: list[dict]) -> dict:
    """
    Returns count of each type: POSITIVE, NEGATIVE, EDGE CASE.
    Full diversity = one of each.
    """
    counts = {"POSITIVE": 0, "NEGATIVE": 0, "EDGE CASE": 0, "UNKNOWN": 0}
    for tc in test_cases:
        tc_type = tc.get("type", "UNKNOWN").upper()
        if tc_type in counts:
            counts[tc_type] += 1
        else:
            counts["UNKNOWN"] += 1

    diversity_score = sum(
        1 for k, v in counts.items()
        if k != "UNKNOWN" and v > 0
    )
    counts["diversity_score"] = f"{diversity_score}/3"
    return counts


# ─────────────────────────────────────────────────────────────
#  Metric 3 — Completeness
#  Are all required fields present in each test case?
# ─────────────────────────────────────────────────────────────

def compute_completeness(test_cases: list[dict]) -> float:
    """
    Each test case has 5 fields: id, title, preconditions, steps, expected_result.
    Score = average % of fields that are non-empty across all test cases.
    """
    required_fields = ["id", "title", "preconditions", "steps", "expected_result"]
    if not test_cases:
        return 0.0

    scores = []
    for tc in test_cases:
        filled = 0
        for field in required_fields:
            val = tc.get(field)
            if val and val not in ("Not specified", "None", "Untitled", "UNKNOWN"):
                if isinstance(val, list):
                    filled += 1 if len(val) > 0 else 0
                else:
                    filled += 1
        scores.append(filled / len(required_fields) * 100)

    return round(sum(scores) / len(scores), 1)


# ─────────────────────────────────────────────────────────────
#  Metric 4 — Specificity
#  Are the test cases specific to the requirement (not generic)?
# ─────────────────────────────────────────────────────────────

def compute_specificity(requirement: str, test_cases: list[dict]) -> float:
    """
    Counts how many unique requirement keywords appear in steps + expected result.
    More = more specific to the requirement.
    """
    stopwords = {
        "a", "an", "the", "is", "are", "was", "were", "be", "been",
        "to", "of", "and", "or", "in", "on", "at", "for", "with",
        "should", "must", "can", "will", "that", "this", "have", "has",
        "it", "its", "by", "as", "from", "up", "not", "but", "if", "user"
    }
    req_keywords = [
        w.lower() for w in re.findall(r"\b\w+\b", requirement)
        if w.lower() not in stopwords and len(w) > 3
    ]

    if not req_keywords:
        return 0.0

    steps_and_expected = " ".join([
        " ".join(tc.get("steps", [])) + " " + tc.get("expected_result", "")
        for tc in test_cases
    ]).lower()

    hits = sum(1 for kw in req_keywords if kw in steps_and_expected)
    return round(hits / len(req_keywords) * 100, 1)


# ─────────────────────────────────────────────────────────────
#  Master evaluator
# ─────────────────────────────────────────────────────────────

def evaluate(requirement: str, rag_result: dict, direct_result: dict) -> dict:
    """
    Compute all metrics for both RAG and Direct LLM pipelines.
    Returns a comparison dict.
    """
    rag_tcs    = rag_result.get("test_cases", [])
    direct_tcs = direct_result.get("test_cases", [])

    return {
        "requirement_coverage": {
            "RAG":    compute_coverage(requirement, rag_tcs),
            "Direct": compute_coverage(requirement, direct_tcs),
            "unit": "%",
            "better": "higher"
        },
        "type_diversity": {
            "RAG":    compute_type_diversity(rag_tcs),
            "Direct": compute_type_diversity(direct_tcs),
        },
        "completeness": {
            "RAG":    compute_completeness(rag_tcs),
            "Direct": compute_completeness(direct_tcs),
            "unit": "%",
            "better": "higher"
        },
        "specificity": {
            "RAG":    compute_specificity(requirement, rag_tcs),
            "Direct": compute_specificity(requirement, direct_tcs),
            "unit": "%",
            "better": "higher"
        },
    }
