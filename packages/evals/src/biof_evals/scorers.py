from __future__ import annotations


def citation_density(answer: str, citation_count: int) -> float:
    word_count = max(1, len(answer.split()))
    return min(1.0, citation_count / (word_count / 20.0))


def heuristic_faithfulness(answer: str, source_snippets: list[str]) -> float:
    """Simple lexical faithfulness proxy in [0,1]."""

    if not source_snippets:
        return 0.0

    source_tokens = {
        token.strip(".,:;!?").lower()
        for snippet in source_snippets
        for token in snippet.split()
        if len(token) > 3
    }

    answer_tokens = {
        token.strip(".,:;!?").lower()
        for token in answer.split()
        if len(token) > 3
    }

    if not answer_tokens:
        return 0.0

    overlap = len(answer_tokens.intersection(source_tokens))
    return min(1.0, overlap / max(1, len(answer_tokens)))
