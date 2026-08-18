"""
Unit & Integration Test Suite for Text Summarizer
--------------------------------------------------
Covers NLP preprocessing, word frequency calculation, sentence scoring,
chronological order preservation, compression metrics, and Flask API endpoints.
"""

import unittest
import json
from app import app
from summarizer import (
    clean_text,
    tokenize_sentences,
    tokenize_words,
    remove_stopwords,
    calculate_word_frequencies,
    score_sentences,
    generate_summary,
    calculate_statistics,
)
from summarizer.utils import (
    count_words,
    count_characters,
    calculate_compression_ratio,
)


class TestNLPPreprocessing(unittest.TestCase):
    """Tests for text cleaning, tokenization, and stopword filtering."""

    def test_clean_text_normal(self):
        raw = "  Hello   world!  \n\n This is   a   test.  "
        cleaned = clean_text(raw)
        self.assertEqual(cleaned, "Hello world! This is a test.")

    def test_clean_text_empty(self):
        self.assertEqual(clean_text(""), "")
        self.assertEqual(clean_text(None), "")
        self.assertEqual(clean_text("    \n\t  "), "")

    def test_sentence_tokenization(self):
        text = "Artificial intelligence is transformative. Machine learning drives automation! Does NLP help?"
        sentences = tokenize_sentences(text)
        self.assertEqual(len(sentences), 3)
        self.assertEqual(sentences[0], "Artificial intelligence is transformative.")
        self.assertEqual(sentences[1], "Machine learning drives automation!")
        self.assertEqual(sentences[2], "Does NLP help?")

    def test_word_tokenization(self):
        sentence = "Natural Language Processing (NLP) is awesome in 2026!"
        words = tokenize_words(sentence)
        self.assertIn("natural", words)
        self.assertIn("language", words)
        self.assertIn("processing", words)
        self.assertIn("nlp", words)
        self.assertIn("2026", words)
        # Punctuation characters should be excluded
        self.assertNotIn("(", words)
        self.assertNotIn(")", words)
        self.assertNotIn("!", words)

    def test_stopword_removal(self):
        words = ["this", "is", "a", "deep", "learning", "algorithm", "for", "the", "system"]
        content_words = remove_stopwords(words)
        self.assertIn("deep", content_words)
        self.assertIn("learning", content_words)
        self.assertIn("algorithm", content_words)
        self.assertIn("system", content_words)
        self.assertNotIn("this", content_words)
        self.assertNotIn("is", content_words)
        self.assertNotIn("a", content_words)
        self.assertNotIn("the", content_words)


class TestSummarizationAlgorithm(unittest.TestCase):
    """Tests for word frequencies, sentence scoring, and summary generation."""

    def setUp(self):
        self.sample_article = (
            "Artificial intelligence is transforming education by providing personalized tutoring. "
            "Machine learning models can analyze individual student performance and recommend study plans. "
            "Natural language processing helps automatically grade essays and summarize textbook chapters. "
            "Educators can use intelligent analytics to detect struggling students before they fall behind. "
            "Overall, AI integration makes high-quality learning materials accessible worldwide."
        )

    def test_word_frequency_normalization(self):
        words = ["ai", "education", "ai", "learning", "ai", "students"]
        freqs = calculate_word_frequencies(words)
        # 'ai' occurs 3 times (max), so weight must be 1.0
        self.assertAlmostEqual(freqs["ai"], 1.0)
        # 'education' occurs 1 time, so weight must be 1/3
        self.assertAlmostEqual(freqs["education"], 1 / 3, places=3)

    def test_sentence_scoring(self):
        sentences = tokenize_sentences(self.sample_article)
        words = remove_stopwords(tokenize_words(self.sample_article))
        freqs = calculate_word_frequencies(words)
        scores = score_sentences(sentences, freqs)

        self.assertEqual(len(scores), len(sentences))
        for idx in range(len(sentences)):
            self.assertIn(idx, scores)
            self.assertGreaterEqual(scores[idx], 0.0)

    def test_summary_generation_medium(self):
        result = generate_summary(self.sample_article, length="medium")
        self.assertIn("summary", result)
        self.assertGreater(len(result["summary"]), 0)
        self.assertEqual(result["original_sentences"], 5)
        # Medium ratio should extract ~2 sentences
        self.assertLessEqual(result["summary_sentences"], result["original_sentences"])
        self.assertGreaterEqual(result["summary_sentences"], 1)

    def test_summary_preserves_sentence_order(self):
        result = generate_summary(self.sample_article, length="medium")
        indices = result["selected_indices"]
        # Indices must strictly be in ascending order
        self.assertEqual(indices, sorted(indices))

    def test_summary_length_presets(self):
        short_res = generate_summary(self.sample_article, length="short")
        long_res = generate_summary(self.sample_article, length="long")
        self.assertLessEqual(short_res["summary_sentences"], long_res["summary_sentences"])

    def test_summary_empty_and_short_edge_cases(self):
        empty_res = generate_summary("")
        self.assertEqual(empty_res["summary"], "")

        one_sent = "Single sentence document is returned as is."
        one_res = generate_summary(one_sent)
        self.assertEqual(one_res["summary"], one_sent)


class TestUtilsAndMetrics(unittest.TestCase):
    """Tests for word/character counting, compression ratio, and statistics."""

    def test_word_and_char_counts(self):
        text = "Deep learning and NLP are exciting fields."
        self.assertEqual(count_words(text), 7)
        self.assertEqual(count_characters(text, include_spaces=True), len(text))
        self.assertEqual(count_characters(text, include_spaces=False), len("DeeplearningandNLPareexcitingfields."))

    def test_compression_ratio(self):
        self.assertEqual(calculate_compression_ratio(100, 30), 70.0)
        self.assertEqual(calculate_compression_ratio(100, 100), 0.0)
        self.assertEqual(calculate_compression_ratio(0, 0), 0.0)

    def test_calculate_statistics(self):
        orig = "Sentence one. Sentence two is longer and has more words. Sentence three."
        summ = "Sentence two is longer and has more words."
        stats = calculate_statistics(orig, summ, original_sentences=3, summary_sentences=1)

        self.assertIn("original_words", stats)
        self.assertIn("summary_words", stats)
        self.assertIn("compression_ratio", stats)
        self.assertGreater(stats["compression_ratio"], 0.0)
        self.assertIn("top_keywords", stats)


class TestFlaskAPI(unittest.TestCase):
    """Integration tests for Flask web routes and API endpoints."""

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True

    def test_index_route(self):
        response = self.app.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Text", response.data)
        self.assertIn(b"Summarizer", response.data)

    def test_health_route(self):
        response = self.app.get("/api/health")
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "healthy")

    def test_summarize_valid_post(self):
        payload = {
            "text": (
                "Artificial intelligence and machine learning are revolutionizing modern computer science. "
                "Natural language processing enables machines to understand human language semantics effectively. "
                "Extractive summarization identifies the most informative sentences in a document. "
                "These systems enhance user productivity across academic and industrial domains."
            ),
            "length": "medium"
        }
        response = self.app.post(
            "/summarize",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "success")
        self.assertIn("summary", data)
        self.assertGreater(data["summary_words"], 0)
        self.assertGreater(data["compression_ratio"], 0)

    def test_summarize_empty_text_returns_400(self):
        payload = {"text": "   "}
        response = self.app.post(
            "/summarize",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "error")

    def test_summarize_too_short_text_returns_400(self):
        payload = {"text": "Just one short sentence."}
        response = self.app.post(
            "/summarize",
            data=json.dumps(payload),
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)
        data = json.loads(response.data)
        self.assertEqual(data["status"], "error")


if __name__ == "__main__":
    unittest.main()
