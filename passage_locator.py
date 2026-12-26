import re


STOP_WORDS = {
    "the", "and", "for", "with", "that",
    "this", "from", "are", "was", "into",
    "can", "has", "have", "their",
}


def get_keywords(text: str) -> set[str]:
    """Extract useful words for matching."""

    words = re.findall(r"\b[a-z]+\b", text.lower())

    return {
        word for word in words
        if len(word) > 2 and word not in STOP_WORDS
    }


def find_relevant_passages(
    claim: str,
    paper_text: str,
    window_size: int = 180,
    overlap: int = 40,
    top_k: int = 3,
) -> list:
    """Rank text passages by keyword overlap."""

    if window_size <= 0 or not 0 <= overlap < window_size:
        raise ValueError("Invalid window size or overlap.")

    if top_k <= 0:
        raise ValueError("top_k must be positive.")

    claim_words = get_keywords(claim)
    words = list(re.finditer(r"\S+", paper_text))

    if not claim_words or not words:
        return []

    matches = []
    step = window_size - overlap

    for i in range(0, len(words), step):
        end = min(i + window_size, len(words))

        start_char = words[i].start()
        end_char = words[end - 1].end()

        passage = paper_text[start_char:end_char]

        shared_words = claim_words & get_keywords(passage)
        score = len(shared_words) / len(claim_words)

        if score > 0:
            matches.append({
                "text": passage,
                "score": score,
                "start_char": start_char,
                "end_char": end_char,
                "matched_keywords": sorted(shared_words),
            })

        if end == len(words):
            break

    matches.sort(key=lambda item: item["score"], reverse=True)

    return matches[:top_k]