"""
Utility Functions Module
------------------------
Provides statistical calculations, word/character metrics, reading time estimations,
and key term extraction for text analysis dashboards.
"""

import re
import math
from collections import Counter
from typing import Dict, List, Any

from .preprocessing import tokenize_words, remove_stopwords


def count_words(text: str) -> int:
    """
    Counts the number of words in a text string.

    Args:
        text (str): Input string.

    Returns:
        int: Total word count.
    """
    if not text or not isinstance(text, str):
        return 0
    words = re.findall(r'\b[\w\'-]+\b', text)
    return len(words)


def count_characters(text: str, include_spaces: bool = True) -> int:
    """
    Counts the characters in a text string.

    Args:
        text (str): Input string.
        include_spaces (bool): Whether to include whitespace in count.

    Returns:
        int: Character count.
    """
    if not text or not isinstance(text, str):
        return 0
    if include_spaces:
        return len(text)
    return len(re.sub(r'\s+', '', text))


def calculate_compression_ratio(original_words: int, summary_words: int) -> float:
    """
    Calculates the text compression percentage:
    Compression Ratio = (1 - summary_words / original_words) * 100

    Args:
        original_words (int): Word count of source text.
        summary_words (int): Word count of generated summary.

    Returns:
        float: Percentage of text reduced (0.0 to 100.0).
    """
    if original_words <= 0:
        return 0.0
    if summary_words >= original_words:
        return 0.0

    ratio = (1.0 - (summary_words / original_words)) * 100.0
    return round(max(0.0, min(100.0, ratio)), 1)


def estimate_reading_time(word_count: int, wpm: int = 200) -> str:
    """
    Estimates human reading time based on an average reading speed of 200 wpm.

    Args:
        word_count (int): Number of words.
        wpm (int): Words per minute benchmark (default: 200).

    Returns:
        str: Human-readable reading time (e.g., "< 1 min", "2 mins").
    """
    if word_count <= 0:
        return "0 min"
    minutes = word_count / wpm
    if minutes < 0.8:
        seconds = max(5, math.ceil(minutes * 60))
        return f"{seconds} sec"
    rounded_mins = math.ceil(minutes)
    return f"{rounded_mins} min{'s' if rounded_mins > 1 else ''}"


def extract_top_keywords(text: str, top_n: int = 6) -> List[Dict[str, Any]]:
    """
    Extracts the most frequent and salient content words from the text
    to provide insightful concept tags on the UI.

    Args:
        text (str): Input text.
        top_n (int): Number of top keywords to extract.

    Returns:
        List[Dict[str, Any]]: List of dicts with keyword and count.
    """
    words = tokenize_words(text)
    content_words = remove_stopwords(words)

    # Filter out numeric tokens and single characters
    content_words = [w for w in content_words if not w.isdigit() and len(w) > 2]

    if not content_words:
        return []

    counts = Counter(content_words)
    top_items = counts.most_common(top_n)

    return [{"word": word, "count": count} for word, count in top_items]


def calculate_statistics(
    original_text: str,
    summary_text: str,
    original_sentences: int,
    summary_sentences: int
) -> Dict[str, Any]:
    """
    Assembles comprehensive statistics comparing the original text and its summary.

    Args:
        original_text (str): Source text.
        summary_text (str): Generated summary text.
        original_sentences (int): Original sentence count.
        summary_sentences (int): Summary sentence count.

    Returns:
        Dict[str, Any]: Consolidated metrics dictionary.
    """
    orig_words = count_words(original_text)
    summ_words = count_words(summary_text)
    orig_chars = count_characters(original_text)
    summ_chars = count_characters(summary_text)

    compression = calculate_compression_ratio(orig_words, summ_words)
    saved_words = max(0, orig_words - summ_words)

    return {
        "original_words": orig_words,
        "summary_words": summ_words,
        "original_characters": orig_chars,
        "summary_characters": summ_chars,
        "original_sentences": original_sentences,
        "summary_sentences": summary_sentences,
        "compression_ratio": compression,
        "words_saved": saved_words,
        "original_reading_time": estimate_reading_time(orig_words),
        "summary_reading_time": estimate_reading_time(summ_words),
        "top_keywords": extract_top_keywords(original_text, top_n=6),
    }
