"""
Text Summarizer Web Application
--------------------------------
Flask Application entry point and API controller for the NLP Text Summarization system.
"""

import os
import logging
from flask import Flask, render_template, request, jsonify

from summarizer import (
    generate_summary,
    calculate_statistics,
    clean_text,
    tokenize_sentences,
)
from summarizer.utils import count_words

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger(__name__)

# Initialize Flask App
app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "nlp-text-summarizer-mca-project-key-2026")


@app.route("/", methods=["GET"])
def index():
    """
    Renders the main Text Summarizer web interface.
    """
    return render_template("index.html")


@app.route("/summarize", methods=["POST"])
def summarize():
    """
    API endpoint to process input text and generate extractive summary.

    Expected JSON Payload:
    {
        "text": "Raw article or text to summarize...",
        "length": "short" | "medium" | "long"
    }

    Returns:
        JSON response with summary text, word metrics, compression ratio,
        sentence counts, and top extracted keywords.
    """
    # 1. Validate request content type
    if not request.is_json:
        return jsonify({
            "status": "error",
            "message": "Invalid request format. Request body must be valid JSON."
        }), 400

    data = request.get_json(silent=True)
    if not data or not isinstance(data, dict):
        return jsonify({
            "status": "error",
            "message": "Empty or malformed JSON payload provided."
        }), 400

    # 2. Extract and validate text input
    raw_text = data.get("text", "")
    if not raw_text or not isinstance(raw_text, str) or not raw_text.strip():
        return jsonify({
            "status": "error",
            "message": "Please enter or paste some text to summarize."
        }), 400

    cleaned = clean_text(raw_text)
    word_count = count_words(cleaned)
    sentences = tokenize_sentences(cleaned)

    # 3. Check for minimum required length to generate a meaningful summary
    if len(sentences) < 2 or word_count < 15:
        return jsonify({
            "status": "error",
            "message": "Please enter at least 2 to 3 full sentences (minimum 15 words) to generate a meaningful summary."
        }), 400

    # 4. Validate summary length parameter
    length_preset = data.get("length", "medium")
    if not isinstance(length_preset, str) or length_preset.lower() not in ["short", "medium", "long"]:
        length_preset = "medium"
    length_preset = length_preset.lower()

    try:
        # 5. Execute NLP Summarization Pipeline
        logger.info(f"Processing summarization request: {word_count} words, {len(sentences)} sentences, preset='{length_preset}'")
        summary_result = generate_summary(cleaned, length=length_preset)

        summary_text = summary_result["summary"]
        original_sents = summary_result["original_sentences"]
        summary_sents = summary_result["summary_sentences"]

        # 6. Calculate statistics and dashboard metrics
        stats = calculate_statistics(
            original_text=cleaned,
            summary_text=summary_text,
            original_sentences=original_sents,
            summary_sentences=summary_sents,
        )

        # 7. Construct response
        response_data = {
            "status": "success",
            "summary": summary_text,
            "original_words": stats["original_words"],
            "summary_words": stats["summary_words"],
            "compression_ratio": stats["compression_ratio"],
            "original_sentences": stats["original_sentences"],
            "summary_sentences": stats["summary_sentences"],
            "original_characters": stats["original_characters"],
            "summary_characters": stats["summary_characters"],
            "words_saved": stats["words_saved"],
            "original_reading_time": stats["original_reading_time"],
            "summary_reading_time": stats["summary_reading_time"],
            "top_keywords": stats["top_keywords"],
            "length_preset": length_preset,
            "selected_indices": summary_result["selected_indices"],
        }

        return jsonify(response_data), 200

    except Exception as e:
        logger.error(f"Error during summarization: {str(e)}", exc_info=True)
        return jsonify({
            "status": "error",
            "message": "An unexpected error occurred while processing the text. Please check your input and try again."
        }), 500


@app.route("/api/health", methods=["GET"])
def health_check():
    """
    Health check endpoint for application monitoring and verification.
    """
    return jsonify({
        "status": "healthy",
        "service": "Text Summarizer NLP Service",
        "version": "1.0.0"
    }), 200


@app.errorhandler(404)
def not_found_error(error):
    if request.path.startswith("/summarize") or request.path.startswith("/api/"):
        return jsonify({"status": "error", "message": "Resource not found."}), 404
    return render_template("index.html"), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "status": "error",
        "message": "Internal server error. Please try again later."
    }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    logger.info(f"Starting Text Summarizer Web App on http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=True)
