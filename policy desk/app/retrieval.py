"""Hybrid search: BM25 keyword ranking + vector cosine similarity fused with RRF."""

import math
from collections import Counter

from app.domain import Chunk, Hit
from app.embeddings import cosine
from app.text import tokens

K1, B = 1.5, 0.75
RRF_K = 60


def bm25_scores(query: list[str], documents: list[list[str]]) -> list[float]:
    """Score documents against query tokens using BM25."""
    if not documents:
        return []
    avg_len = sum(len(doc) for doc in documents) / len(documents)
    doc_freq = Counter(word for doc in documents for word in set(doc))
    total_docs = len(documents)
    scores: list[float] = []
    for doc in documents:
        counts = Counter(doc)
        score = 0.0
        for word in set(query):
            tf = counts[word]
            if not tf:
                continue
            idf = math.log(1 + (total_docs - doc_freq[word] + 0.5) / (doc_freq[word] + 0.5))
            norm = 1 - B + B * len(doc) / avg_len
            score += idf * tf * (K1 + 1) / (tf + K1 * norm)
        scores.append(score)
    return scores


def reciprocal_rank_fusion(rankings: list[list[int]], k: int = RRF_K) -> dict[int, float]:
    """Combine multiple ranked item lists by position only."""
    fused: dict[int, float] = {}
    for ranking in rankings:
        for position, item in enumerate(ranking, start=1):
            fused[item] = fused.get(item, 0.0) + 1 / (k + position)
    return fused


def search(
    question: str,
    query_vector: list[float],
    chunks: list[Chunk],
    min_similarity: float,
    limit: int = 3,
) -> list[Hit]:
    """Return up to `limit` relevant chunks, or [] if nothing passes the gate."""
    query = tokens(question)
    if not query or not chunks:
        return []
    documents = [tokens(f"{c.doc_title} {c.section} {c.text}") for c in chunks]
    keyword = bm25_scores(query, documents)
    similar = [cosine(query_vector, c.embedding) for c in chunks]
    order = range(len(chunks))
    fused = reciprocal_rank_fusion(
        [
            sorted((i for i in order if keyword[i] > 0), key=lambda i: -keyword[i]),
            sorted(order, key=lambda i: -similar[i])[:20],
        ]
    )
    needed = min(2, len(set(query)))
    hits: list[Hit] = []
    for index in sorted(fused, key=lambda i: (-fused[i], i)):
        overlap = len(set(query) & set(documents[index]))
        # Relevance gate: drop weak matches unless enough query terms overlap or vector
        # similarity exceeds min_similarity, so unrelated questions return empty [].
        if overlap >= needed or similar[index] >= min_similarity:
            hits.append(Hit(chunks[index], fused[index], overlap, similar[index]))
        if len(hits) == limit:
            break
    return hits
