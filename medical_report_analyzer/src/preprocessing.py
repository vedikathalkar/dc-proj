"""
NLP preprocessing.

IMPORTANT: clean_medical_text() below is copied verbatim from Section 6 of the
Kaggle training notebook (Medical_Report_Analyzer_Training.ipynb). The saved
TF-IDF vectorizer, Bi-LSTM tokenizer, and classifiers were all fit on text
produced by this exact function. If the training notebook's cleaning
function is ever changed, this copy MUST be updated to match -- otherwise
inference-time features will not match what the models were trained on.
"""

import re

_STOPWORDS = None
_LEMMATIZER = None


def _ensure_nltk_ready():
    """Lazily download/load NLTK resources on first use (cached after that)."""
    global _STOPWORDS, _LEMMATIZER
    if _STOPWORDS is not None and _LEMMATIZER is not None:
        return

    import nltk
    for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet", "omw-1.4"]:
        try:
            nltk.download(pkg, quiet=True)
        except Exception:
            pass

    from nltk.corpus import stopwords
    from nltk.stem import WordNetLemmatizer

    _STOPWORDS = set(stopwords.words("english"))
    _LEMMATIZER = WordNetLemmatizer()


def clean_medical_text(text: str) -> str:
    """
    Lowercase, normalize whitespace, strip irrelevant punctuation/numbers-only
    noise, tokenize, remove stopwords, and lemmatize -- while preserving
    medically meaningful terms (standard English stopwords only; hyphenated
    and alphanumeric medical tokens are kept intact).

    Must stay identical to Section 6 of the training notebook.
    """
    if not isinstance(text, str) or not text.strip():
        return ""

    _ensure_nltk_ready()
    from nltk.tokenize import word_tokenize

    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", " ", text)
    text = re.sub(r"[^a-z0-9\s\-]", " ", text)  # keep hyphenated medical terms
    text = re.sub(r"\s+", " ", text).strip()

    tokens = word_tokenize(text)
    tokens = [t for t in tokens if t not in _STOPWORDS and len(t) > 1]
    tokens = [_LEMMATIZER.lemmatize(t) for t in tokens]
    return " ".join(tokens)


def text_stats(raw_text: str) -> dict:
    """Basic stats shown after extraction: word count, char count, reading time."""
    if not raw_text:
        return {"word_count": 0, "char_count": 0, "reading_minutes": 0.0}

    words = raw_text.split()
    word_count = len(words)
    char_count = len(raw_text)
    # Average adult silent-reading speed ~200-230 wpm; use 200 for a conservative estimate.
    reading_minutes = round(word_count / 200, 1)

    return {
        "word_count": word_count,
        "char_count": char_count,
        "reading_minutes": reading_minutes,
    }
