"""
Extractive Summarization Module
-------------------------------
Implements the core NLP extractive summarization algorithm based on
word frequency calculation, sentence scoring, length control, and
original chronological sentence order preservation.
"""

import math
from collections import Counter
from typing import Dict, List, Tuple, Any

from .preprocessing import (
    clean_text,
    tokenize_sentences,
    tokenize_words,
    remove_stopwords,
    get_lemmatized_tokens,
)

# Standard length compression ratio presets
LENGTH_RATIOS = {
    "short": 0.20,    # ~20% of original sentences
    "medium": 0.35,   # ~35% of original sentences
    "long": 0.50,     # ~50% of original sentences
}


def calculate_word_frequencies(words: List[str]) -> Dict[str, float]:
    """
    Calculates the occurrence frequency of meaningful words and normalizes
    them by the maximum frequency found in the corpus.

    Normalized Weight:
        W(w) = freq(w) / max_freq

    Args:
        words (List[str]): Filtered, lowercase tokens (stopwords removed).

    Returns:
        Dict[str, float]: Dictionary mapping words to normalized weights (0.0 to 1.0).
    """
    if not words:
        return {}

    counts = Counter(words)
    max_frequency = max(counts.values())

    # Normalize frequencies between 0.0 and 1.0
    normalized_weights = {
        word: count / max_frequency
        for word, count in counts.items()
    }
    return normalized_weights


def score_sentences(
    sentences: List[str],
    word_frequencies: Dict[str, float],
    use_length_normalization: bool = True
) -> Dict[int, float]:
    """
    Calculates importance score for each sentence based on the normalized
    frequencies of its constituent words.

    Sentence Score Formulation:
        Raw Score = Sum(W(w) for w in sentence)
        Normalized Score = Raw Score / (len(sentence_words) ** 0.5)

    Normalizing by square root of length ensures:
    1. Sentences with high concentration of key concepts score higher.
    2. Overly long run-on sentences do not artificially dominate the ranking.

    Args:
        sentences (List[str]): List of segmented sentences.
        word_frequencies (Dict[str, float]): Normalized word weights.
        use_length_normalization (bool): Whether to dampen length bias.

    Returns:
        Dict[int, float]: Mapping from sentence index (0..N-1) to score.
    """
    sentence_scores: Dict[int, float] = {}

    for idx, sentence in enumerate(sentences):
        words = tokenize_words(sentence)
        if not words:
            sentence_scores[idx] = 0.0
            continue

        # Sum frequency weights of content words in this sentence
        raw_score = sum(word_frequencies.get(w, 0.0) for w in words)

        # Apply damping factor based on sentence length
        if use_length_normalization and len(words) > 0:
            # Square-root length normalization balances density vs coverage
            normalized_score = raw_score / math.sqrt(len(words))
        else:
            normalized_score = raw_score

        # Slightly boost the first sentence (lead paragraph bias common in articles)
        if idx == 0:
            normalized_score *= 1.15

        sentence_scores[idx] = round(normalized_score, 4)

    return sentence_scores


def generate_summary(
    text: str,
    length: str = "medium",
    custom_count: int = None
) -> Dict[str, Any]:
    """
    Executes the complete end-to-end extractive summarization pipeline:
    1. Clean & normalize text.
    2. Tokenize text into sentences.
    3. Tokenize words & remove stopwords.
    4. Calculate normalized word frequency weights.
    5. Compute importance score for each sentence.
    6. Select top-K highest scoring sentences based on requested ratio.
    7. Preserve original chronological sentence order.
    8. Generate the summary text.

    Args:
        text (str): Raw input text to summarize.
        length (str): Summary length preset ('short', 'medium', 'long').
        custom_count (int, optional): Explicit number of sentences to extract.

    Returns:
        Dict[str, Any]: Detailed summarization result including summary text,
                        sentence counts, and scored sentence details.
    """
    cleaned = clean_text(text)
    if not cleaned:
        return {
            "summary": "",
            "original_sentences": 0,
            "summary_sentences": 0,
            "selected_indices": [],
            "sentence_scores": {},
        }

    sentences = tokenize_sentences(cleaned)
    total_sentences = len(sentences)

    # Edge case: If text has 1 or 2 sentences, return as is
    if total_sentences <= 2:
        return {
            "summary": cleaned,
            "original_sentences": total_sentences,
            "summary_sentences": total_sentences,
            "selected_indices": list(range(total_sentences)),
            "sentence_scores": {i: 1.0 for i in range(total_sentences)},
        }

    # Step 3: Tokenize words and remove stopwords
    all_words = tokenize_words(cleaned)
    content_words = remove_stopwords(all_words)

    # If all words were stopwords or empty, fallback to simple leading sentences
    if not content_words:
        content_words = all_words

    # Step 4: Calculate normalized word frequencies
    word_freqs = calculate_word_frequencies(content_words)

    # Step 5: Score each sentence
    sentence_scores = score_sentences(sentences, word_freqs)

    # Step 6: Determine number of sentences to select
    if custom_count is not None and custom_count > 0:
        target_count = min(custom_count, total_sentences)
    else:
        ratio = LENGTH_RATIOS.get(length.lower(), 0.35)
        target_count = max(1, math.ceil(total_sentences * ratio))
        # Ensure target_count does not exceed total sentences
        target_count = min(target_count, total_sentences)

    # Step 7: Rank sentences by score in descending order
    ranked_indices = sorted(
        sentence_scores.keys(),
        key=lambda idx: sentence_scores[idx],
        reverse=True
    )
    
    # Pick top-K indices
    selected_indices = ranked_indices[:target_count]

    # Step 8: CRITICAL - Sort selected indices back to original chronological order
    selected_indices.sort()

    # Step 9: Reconstruct summary text
    summary_sentences = [sentences[idx] for idx in selected_indices]
    summary = " ".join(summary_sentences)

    return {
        "summary": summary,
        "original_sentences": total_sentences,
        "summary_sentences": len(summary_sentences),
        "selected_indices": selected_indices,
        "sentence_scores": sentence_scores,
    }
