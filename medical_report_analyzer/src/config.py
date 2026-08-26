"""
Centralized configuration for the Medical Report Analyzer.

Change MODELS_DIR (or any individual path below) if the trained artifacts
from the Kaggle training notebook are stored somewhere else. Every model
path is optional at runtime -- src/classifier.py and src/ner.py check for
existence before loading and degrade gracefully if a file is missing.
"""

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent
MODELS_DIR = BASE_DIR / "models"

MODEL_PATHS = {
    # MTSamples / specialty classification
    "specialty_classifier": MODELS_DIR / "specialty_classifier.pkl",
    "tfidf_vectorizer": MODELS_DIR / "specialty_tfidf_vectorizer.pkl",
    "label_encoder": MODELS_DIR / "specialty_label_encoder.pkl",

    # Bi-LSTM specialty classification
    "bilstm_model": MODELS_DIR / "bilstm_specialty_classifier.keras",
    "bilstm_tokenizer": MODELS_DIR / "bilstm_tokenizer.pkl",

    # Clinical NER
    "ner_model": MODELS_DIR / "medical_ner_model",

    # Secondary Medical Text classification
    "medical_text_classifier": MODELS_DIR / "medical_text_classifier.pkl",
    "medical_text_tfidf": MODELS_DIR / "medical_text_tfidf_vectorizer.pkl",
    "medical_text_label_encoder": MODELS_DIR / "medical_text_label_encoder.pkl",

    # Metadata
    "metadata": MODELS_DIR / "model_metadata.json",
}

# Sequence length used when the Bi-LSTM path is active. Overridden at runtime
# from model_metadata.json if that file is present and contains this value.
DEFAULT_BILSTM_MAX_SEQ_LEN = 300

# ---------------------------------------------------------------------------
# Database
# ---------------------------------------------------------------------------

DB_PATH = BASE_DIR / "history.db"

# By default, full extracted report text is NOT persisted to the history
# database -- only a short summary/result, per the privacy requirements.
STORE_FULL_TEXT_IN_HISTORY = False

# ---------------------------------------------------------------------------
# Upload / extraction
# ---------------------------------------------------------------------------

ALLOWED_EXTENSIONS = ["pdf", "docx", "txt"]
MAX_UPLOAD_MB = 20

# Below this character count, a PDF is treated as "little/no extractable
# text" and OCR is offered.
PDF_MIN_TEXT_CHARS_BEFORE_OCR_PROMPT = 40

# ---------------------------------------------------------------------------
# Theme (light, healthcare-inspired palette)
# ---------------------------------------------------------------------------

THEME = {
    "background": "#F7F9FB",
    "card": "#FFFFFF",
    "primary": "#3E7CB1",     # soft blue
    "secondary": "#4FB0A5",   # soft teal
    "text": "#2E333A",        # dark gray
    "text_muted": "#6B7280",
    "border": "#E3E8EE",
    "success": "#5FAE7C",
    "warning": "#D9A441",
    "error": "#D9685E",
}

APP_TITLE = "Medical Report Analyzer"
APP_TAGLINE = "AI-assisted analysis of medical reports using Natural Language Processing"
DISCLAIMER_SHORT = "Educational prototype — not a clinical diagnostic system."
DISCLAIMER_LONG = (
    "This application is an educational AI prototype. It does not provide "
    "medical diagnosis, treatment recommendations, or professional medical advice. "
    "All predictions and extracted information are AI-generated and informational "
    "only, and should be independently verified by a qualified professional."
)

PAGES = [
    ("🏠 Home", "home"),
    ("📄 Analyze Report", "analyze"),
    ("🧬 Medical Entities", "entities"),
    ("📊 Analytics", "analytics"),
    ("📚 Report History", "history"),
    ("ℹ️ About Project", "about"),
]
