# Text Summarization System Using NLP

A full-featured, professional, extractive **Text Summarization Web Application** built using **Python, Flask, NLTK, spaCy, and Vanilla HTML5/CSS3/JavaScript**. 

Designed for **MCA/B.Tech final year college projects, portfolio showcases, and technical interview demonstrations**.

---

## 📌 Project Overview

This project accepts any raw article, research paper snippet, or document and produces a coherent, concise summary by analyzing linguistic importance and sentence saliency. Unlike simple truncation, it uses an **extractive Natural Language Processing (NLP)** pipeline to score every sentence based on normalized word frequencies and filters out non-essential stop words.

### Key Highlights
- **Zero Database Dependency:** Runs completely in-memory with zero database setup required.
- **Dual NLP Engine:** Combines the tokenization and corpus strength of **NLTK** with advanced linguistic processing in **spaCy**.
- **Interactive UI:** Real-time character & word counters, length presets (Short 20%, Medium 35%, Long 50%), one-click clipboard copy, TXT file download, and Web Speech synthesis (read aloud).
- **Analytics Dashboard:** Live metrics for word count, compression ratio (\%), sentence reduction, estimated reading time, and key concept tags.

---

## 🛠️ Technology Stack

| Layer | Technologies |
|---|---|
| **Backend** | Python 3.x, Flask |
| **NLP & Computation** | NLTK, spaCy, NumPy |
| **Frontend** | HTML5, CSS3 (Modern Grid, Flexbox, Glassmorphism), Vanilla JavaScript |
| **Testing** | Python `unittest` |

---

## 🔄 NLP Architecture & Pipeline

```
[Raw Input Text]
       │
       ▼
[1. Text Cleaning & Normalization]
       │  (Whitespace cleanup, strip non-printable characters)
       ▼
[2. Sentence Tokenization]
       │  (NLTK sent_tokenize / Regex segmentation)
       ▼
[3. Word Tokenization & Lowercasing]
       │  (NLTK word_tokenize, punctuation filtering)
       ▼
[4. Stopword Removal & Lemmatization]
       │  (NLTK English stopwords + spaCy lemmatization)
       ▼
[5. Word Frequency Calculation]
       │  (Normalized word weights: W(w) = freq(w) / max_freq)
       ▼
[6. Sentence Scoring & Length Normalization]
       │  (Score(S) = Sum(W(w)) / sqrt(len(S)))
       ▼
[7. Top-K Sentence Selection]
       │  (Select highest scoring sentences based on length preset)
       ▼
[8. Chronological Order Preservation]
       │  (Reorder selected sentences to maintain original narrative flow)
       ▼
[Final Coherent Summary]
```

---

## 📐 Summarization Algorithm & Mathematical Formulation

### 1. Normalized Word Frequency Weight
For each unique meaningful word $w$ (excluding stopwords and punctuation):

$$W(w) = \frac{\text{freq}(w)}{\max_{k} \text{freq}(k)}$$

where:
- $\text{freq}(w)$ is the occurrence count of word $w$.
- $\max_{k} \text{freq}(k)$ is the highest frequency of any word in the text.
- $W(w) \in [0.0, 1.0]$.

### 2. Sentence Scoring with Damping
For each sentence $S_i$ containing content words $\{w_1, w_2, \dots, w_m\}$:

$$\text{Score}(S_i) = \frac{\sum_{w \in S_i} W(w)}{\sqrt{|S_i|}} \times \text{LeadBonus}$$

*Normalizing by $\sqrt{|S_i|}$ prevents overly long or run-on sentences from unfairly dominating the summary.*

### 3. Chronological Order Preservation
If sentences are chosen at indices $I = \{i_1, i_2, \dots, i_k\}$, the indices are sorted such that $i_1 < i_2 < \dots < i_k$ before generating the summary text. This ensures original contextual coherence and logical flow.

### 4. Compression Ratio
$$\text{Compression Ratio} = \left(1 - \frac{\text{Summary Word Count}}{\text{Original Word Count}}\right) \times 100\%$$

---

## 📂 Project Structure

```
Text Summarizer/
├── app.py                     # Flask application entry point & API routes
├── requirements.txt           # Python package dependencies
├── README.md                  # Detailed documentation & MCA interview prep
├── .gitignore                 # Git ignore configuration
│
├── summarizer/                # Core NLP Engine Package
│   ├── __init__.py            # Package initialization & NLTK/spaCy loaders
│   ├── preprocessing.py       # Cleaning, tokenization, stopword removal
│   ├── summarization.py       # Frequency calculation, scoring, extractive summarizer
│   └── utils.py               # Statistics, compression ratio, reading time
│
├── templates/
│   └── index.html             # Responsive HTML5 layout
│
├── static/
│   ├── css/
│   │   └── style.css          # Modern CSS with custom variables, cards, animations
│   └── js/
│       └── script.js          # Client-side controller (live counters, AJAX, speech)
│
└── tests/
    └── test_summarizer.py     # Unit test suite (19 tests covering pipeline & API)
```

---

## 🚀 Setup & Installation

### Step 1: Clone or Navigate to the Project Directory
```bash
cd "Text Summarizer"
```

### Step 2: Create and Activate a Virtual Environment (Recommended)
On Windows:
```bash
python -m venv venv
venv\Scripts\activate
```
On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 4 (Optional): Install the spaCy English Model
```bash
python -m spacy download en_core_web_sm
```
*(Note: If spaCy model is not installed, the application automatically falls back to the robust NLTK engine with zero disruption).*

### Step 5: Run the Web Application
```bash
python app.py
```

### Step 6: Open in Browser
Visit **`http://127.0.0.1:5000`** in your web browser.

---

## 🧪 Running Automated Unit Tests

Run the test suite using Python's built-in `unittest` runner:

```bash
python -m unittest discover -s tests -p "test_*.py" -v
```

All 19 tests cover:
- Text cleaning and whitespace normalization
- Sentence and word tokenization
- Stopword removal
- Word frequency weight calculation
- Extractive sentence scoring and ranking
- Chronological sentence order preservation
- Compression ratio and word metrics calculation
- Flask endpoints (`GET /`, `POST /summarize`, `GET /api/health`, and error handling)

---

## 🎓 MCA / Viva Interview Preparation Q&A

Here are clear answers to commonly asked questions during academic project reviews and technical interviews:

### 1. What is Natural Language Processing (NLP)?
> NLP is a subfield of Artificial Intelligence (AI) and computational linguistics focused on enabling computers to understand, interpret, process, and generate human language in a meaningful way.

### 2. What is Text Summarization?
> Text summarization is the computational process of shortening a set of data or text documents into a condensed version while preserving the key information and overall meaning.

### 3. What is the difference between Extractive and Abstractive Summarization?
> - **Extractive Summarization:** Identifies and extracts the most salient, important sentences directly from the original source text without altering the words.
> - **Abstractive Summarization:** Generates new sentences from scratch using deep learning sequence-to-sequence models (e.g., T5, BART, GPT) to paraphrase the core ideas.

### 4. Why did we use NLTK in this project?
> The Natural Language Toolkit (NLTK) provides battle-tested corpora, comprehensive stopword lists, and efficient tokenizers (`sent_tokenize`, `word_tokenize`) ideal for fast text preprocessing and scoring.

### 5. Why did we use spaCy?
> spaCy is an industrial-strength NLP library optimized for production performance, offering rich linguistic capabilities including Part-Of-Speech (POS) tagging and lemmatization.

### 6. What is Tokenization?
> Tokenization is the process of breaking unstructured text into smaller semantic units:
> - **Sentence Tokenization:** Splitting paragraphs into individual sentences.
> - **Word Tokenization:** Splitting sentences into individual words/tokens.

### 7. What are Stopwords and why do we remove them?
> Stopwords are high-frequency grammatical words (e.g., *the, is, at, which, on*) that carry syntactic structure but little informational value for sentence importance scoring. Removing them leaves content-heavy keywords.

### 8. How is Word Frequency calculated?
> We count how often each content word appears and divide it by the maximum word count in the document:
> $$W(w) = \frac{\text{freq}(w)}{\max_k \text{freq}(k)}$$

### 9. How does Sentence Scoring work?
> Each sentence receives a score equal to the sum of the normalized frequency weights of the words it contains, normalized by $\sqrt{\text{sentence length}}$ to prevent long sentences from dominating.

### 10. How is the final summary selected?
> Sentences are ranked in descending order of their computed scores. Based on the selected length ratio (e.g., 20% for Short, 35% for Medium, 50% for Long), the top-K highest scoring sentences are selected.

### 11. Why is Sentence Order preserved?
> If sentences were presented in descending score order, the summary would lose logical narrative progression and readability. Re-sorting the selected sentences by their original appearance maintains chronological narrative flow.

### 12. How does Flask connect Frontend and Backend?
> Flask serves the static HTML/CSS/JS files via the `GET /` route. When the user clicks "Summarize Text", JavaScript sends an asynchronous `POST /summarize` fetch request containing a JSON payload. Flask executes the NLP pipeline and returns structured JSON containing the summary and metrics.

### 13. How is the Compression Ratio calculated?
> $$\text{Compression Ratio} = \left(1 - \frac{\text{Summary Words}}{\text{Original Words}}\right) \times 100\%$$

---

## 🔮 Future Improvements

1. **Abstractive Transformer Models:** Integrate Hugging Face transformers (`facebook/bart-large-cnn` or `google/t5-base`) for generative paraphrasing.
2. **File Upload Support:** Add support for `.pdf`, `.docx`, and `.txt` document uploads via `PyPDF2` / `python-docx`.
3. **Multi-Language Support:** Extend tokenization and stopword removal to French, Spanish, German, and Hindi.
4. **URL / Web Article Summarization:** Add web scraping via `BeautifulSoup` to summarize online news and blog posts directly from a URL.

---

## 📄 License
MIT License. Open source and free for educational and research use.
