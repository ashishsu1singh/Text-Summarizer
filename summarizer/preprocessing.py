"""
Text Preprocessing Module
--------------------------
Handles text cleaning, sentence segmentation, word tokenization,
stopword filtering, and linguistic lemmatization using NLTK and spaCy.
"""

import re
import string
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import sent_tokenize, word_tokenize

def clean_text(text: str) -> str:
    """
    Cleans and normalizes raw text input.
    - Strips leading and trailing whitespace.
    - Replaces multiple consecutive spaces, tabs, and newlines with a single space.
    - Removes non-printable characters.

    Args:
        text (str): Raw input string.

    Returns:
        str: Normalized, cleaned string.
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Remove control/non-printable characters except standard whitespace
    cleaned = re.sub(r"[\r\f\v]+", " ", text)
    # Replace multiple spaces/newlines with a single space while keeping standard punctuation
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip()


def tokenize_sentences(text: str) -> list[str]:
    """
    Splits input text into a list of individual sentences using NLTK's sent_tokenize.
    Falls back to regular expression splitting if NLTK tokenizer fails.

    Args:
        text (str): Input text.

    Returns:
        list[str]: Non-empty sentence strings.
    """
    cleaned = clean_text(text)
    if not cleaned:
        return []

    try:
        raw_sentences = sent_tokenize(cleaned)
    except Exception:
        # Fallback regular expression sentence splitter
        raw_sentences = re.split(r'(?<=[.!?])\s+', cleaned)

    # Trim and filter out empty sentences or single punctuation marks
    sentences = [
        s.strip()
        for s in raw_sentences
        if s.strip() and re.search(r'\w', s)
    ]
    return sentences


def get_english_stopwords() -> set[str]:
    """
    Retrieves the set of standard English stopwords from NLTK.
    Provides a built-in fallback set if NLTK corpus cannot be loaded.

    Returns:
        set[str]: Stopwords in lowercase.
    """
    try:
        return set(stopwords.words("english"))
    except Exception:
        # Robust fallback stopword list for English
        return {
            "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
            "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
            "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't",
            "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down", "during",
            "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't",
            "have", "haven't", "having", "he", "he'd", "he'll", "he's", "her", "here",
            "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i",
            "i'd", "i'll", "i'm", "i've", "if", "in", "into", "is", "isn't", "it", "it's",
            "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself",
            "no", "nor", "not", "of", "off", "on", "once", "only", "or", "other", "ought",
            "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she",
            "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such",
            "than", "that", "that's", "the", "their", "theirs", "them", "themselves",
            "then", "there", "there's", "these", "they", "they'd", "they'll", "they're",
            "they've", "this", "those", "through", "to", "too", "under", "until", "up",
            "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were",
            "weren't", "what", "what's", "when", "when's", "where", "where's", "which",
            "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would",
            "wouldn't", "you", "you'd", "you'll", "you're", "you've", "your", "yours",
            "yourself", "yourselves"
        }


def tokenize_words(text: str) -> list[str]:
    """
    Tokenizes text into words, lowercases them, and strips punctuation.

    Args:
        text (str): Input text or sentence.

    Returns:
        list[str]: Cleaned word tokens.
    """
    if not text:
        return []

    try:
        tokens = word_tokenize(text)
    except Exception:
        tokens = re.findall(r'\b\w+\b', text)

    # Convert to lowercase and filter out pure punctuation or non-alphanumeric
    words = [
        token.lower()
        for token in tokens
        if token not in string.punctuation and re.search(r'[a-zA-Z0-9]', token)
    ]
    return words


def remove_stopwords(words: list[str]) -> list[str]:
    """
    Filters out common stopwords and short punctuation tokens from a list of words.

    Args:
        words (list[str]): List of lowercased words.

    Returns:
        list[str]: Filtered list containing only content words.
    """
    stop_words = get_english_stopwords()
    return [w for w in words if w not in stop_words and len(w) > 1]


def get_lemmatized_tokens(text: str) -> list[str]:
    """
    Performs linguistic tokenization and lemmatization using spaCy.
    Extracts base forms (lemmas) for content words (nouns, verbs, adjectives).

    Args:
        text (str): Input text.

    Returns:
        list[str]: Lemmatized meaningful tokens.
    """
    from . import get_spacy_model
    spacy_nlp = get_spacy_model()

    if spacy_nlp is not None:
        doc = spacy_nlp(text)
        lemmas = [
            token.lemma_.lower()
            for token in doc
            if not token.is_stop and not token.is_punct and token.is_alpha and len(token) > 1
        ]
        return lemmas

    # Fallback to NLTK word tokenization and stopword removal
    return remove_stopwords(tokenize_words(text))
