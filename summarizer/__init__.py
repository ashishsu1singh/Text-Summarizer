"""
Text Summarizer Package
-----------------------
A modular, extractive Natural Language Processing (NLP) text summarization engine
built using NLTK and spaCy.
"""

import logging
import nltk

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Ensure required NLTK resources are available
REQUIRED_NLTK_RESOURCES = [
    ("tokenizers/punkt", "punkt"),
    ("tokenizers/punkt_tab", "punkt_tab"),
    ("corpora/stopwords", "stopwords"),
]

def ensure_nltk_resources():
    """
    Checks for required NLTK datasets and downloads them automatically if missing.
    Prevents runtime crashes due to uninstalled corpus/tokenizers.
    """
    for path, resource_name in REQUIRED_NLTK_RESOURCES:
        try:
            nltk.data.find(path)
        except (LookupError, IndexError):
            try:
                logger.info(f"Downloading missing NLTK resource: {resource_name}...")
                nltk.download(resource_name, quiet=True)
            except Exception as e:
                logger.warning(f"Could not download NLTK resource '{resource_name}': {e}")

# Run verification upon import
ensure_nltk_resources()

# Optional spaCy initialization with graceful fallback
nlp = None
def get_spacy_model():
    """
    Safely loads the spaCy English model ('en_core_web_sm').
    Returns None if the model is not installed.
    """
    global nlp
    if nlp is not None:
        return nlp
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        logger.info("Loaded spaCy model: en_core_web_sm")
    except Exception as e:
        logger.warning(f"spaCy 'en_core_web_sm' model not loaded: {e}. Falling back to NLTK.")
        nlp = None
    return nlp

from .preprocessing import (
    clean_text,
    tokenize_sentences,
    tokenize_words,
    remove_stopwords,
    get_lemmatized_tokens,
)
from .summarization import (
    calculate_word_frequencies,
    score_sentences,
    generate_summary,
)
from .utils import (
    calculate_statistics,
    extract_top_keywords,
)

__all__ = [
    "clean_text",
    "tokenize_sentences",
    "tokenize_words",
    "remove_stopwords",
    "get_lemmatized_tokens",
    "calculate_word_frequencies",
    "score_sentences",
    "generate_summary",
    "calculate_statistics",
    "extract_top_keywords",
    "get_spacy_model",
]
