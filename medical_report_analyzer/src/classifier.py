"""
Specialty classification: model loading + prediction.

Loading is done through small load_*() functions (as requested) so each
artifact's presence can be checked independently, but the page code should
generally call get_active_specialty_model() / predict_specialty(), which
pick the single best available model (classical vs Bi-LSTM) per
model_metadata.json and avoid loading a model that won't be used.
"""

import json
from dataclasses import dataclass
from typing import Optional

import streamlit as st

from src.config import MODEL_PATHS, DEFAULT_BILSTM_MAX_SEQ_LEN
from src.preprocessing import clean_medical_text


@dataclass
class SpecialtyPrediction:
    label: Optional[str] = None
    confidence: Optional[float] = None       # 0-100, or None if unavailable
    model_used: Optional[str] = None         # "classical" or "bilstm"
    success: bool = False
    error: Optional[str] = None


def _path_exists(key: str) -> bool:
    return MODEL_PATHS[key].exists()


@st.cache_data(show_spinner=False)
def load_metadata() -> dict:
    if not _path_exists("metadata"):
        return {}
    try:
        with open(MODEL_PATHS["metadata"], "r") as f:
            return json.load(f)
    except Exception:
        return {}


@st.cache_resource(show_spinner=False)
def load_specialty_model():
    """Load the classical specialty classifier (.pkl), or None if unavailable."""
    if not _path_exists("specialty_classifier"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["specialty_classifier"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_vectorizer():
    if not _path_exists("tfidf_vectorizer"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["tfidf_vectorizer"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_label_encoder():
    if not _path_exists("label_encoder"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["label_encoder"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_bilstm_model():
    if not _path_exists("bilstm_model"):
        return None
    try:
        from tensorflow.keras.models import load_model
        return load_model(MODEL_PATHS["bilstm_model"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_bilstm_tokenizer():
    if not _path_exists("bilstm_tokenizer"):
        return None
    import pickle
    try:
        with open(MODEL_PATHS["bilstm_tokenizer"], "rb") as f:
            return pickle.load(f)
    except Exception:
        return None


def get_available_specialty_paths() -> dict:
    """Report which artifacts for each specialty-classification path exist."""
    classical_ready = _path_exists("specialty_classifier") and _path_exists("tfidf_vectorizer") and _path_exists("label_encoder")
    bilstm_ready = _path_exists("bilstm_model") and _path_exists("bilstm_tokenizer") and _path_exists("label_encoder")
    return {"classical": classical_ready, "bilstm": bilstm_ready}


def choose_active_model_type() -> Optional[str]:
    """
    Decide whether to use the classical model or the Bi-LSTM, based on the
    metrics recorded in model_metadata.json (macro F1), falling back to
    whichever single path actually has all of its artifacts on disk.
    Never loads more than one model for the final prediction.
    """
    available = get_available_specialty_paths()
    if not available["classical"] and not available["bilstm"]:
        return None
    if available["classical"] and not available["bilstm"]:
        return "classical"
    if available["bilstm"] and not available["classical"]:
        return "bilstm"

    # Both available -- use recorded macro F1 from metadata to pick the winner.
    metadata = load_metadata()
    try:
        comp = metadata["components"]["specialty_classification"]
        classical_f1 = comp["best_classical_model"]["metrics"]["macro_f1"]
        bilstm_f1 = comp["bilstm_model"]["metrics"]["macro_f1"]
        return "classical" if classical_f1 >= bilstm_f1 else "bilstm"
    except Exception:
        return "classical"  # sensible default if metadata is missing/malformed


def predict_specialty(raw_text: str) -> SpecialtyPrediction:
    """Run the single best available specialty-classification model on raw_text."""
    if not raw_text or not raw_text.strip():
        return SpecialtyPrediction(success=False, error="No text available to classify.")

    model_type = choose_active_model_type()
    if model_type is None:
        return SpecialtyPrediction(
            success=False,
            error="Model artifact not found. Please place the trained model in the models/ directory.",
        )

    cleaned = clean_medical_text(raw_text)
    if not cleaned:
        return SpecialtyPrediction(success=False, error="Text could not be preprocessed for classification.")

    label_encoder = load_label_encoder()
    if label_encoder is None:
        return SpecialtyPrediction(success=False, error="Label encoder artifact not found.")

    if model_type == "classical":
        model = load_specialty_model()
        vectorizer = load_vectorizer()
        if model is None or vectorizer is None:
            return SpecialtyPrediction(success=False, error="Classical specialty model artifacts not found.")
        try:
            vec = vectorizer.transform([cleaned])
            pred_encoded = model.predict(vec)
            label = label_encoder.inverse_transform(pred_encoded)[0]

            confidence = None
            if hasattr(model, "predict_proba"):
                try:
                    probs = model.predict_proba(vec)[0]
                    confidence = round(float(max(probs)) * 100, 1)
                except Exception:
                    confidence = None
            elif hasattr(model, "decision_function"):
                # LinearSVC has no calibrated probability -- do not invent a confidence score.
                confidence = None

            return SpecialtyPrediction(label=str(label), confidence=confidence, model_used="classical", success=True)
        except Exception as e:
            return SpecialtyPrediction(success=False, error=f"Classification failed: {e}")

    else:  # bilstm
        model = load_bilstm_model()
        tokenizer = load_bilstm_tokenizer()
        if model is None or tokenizer is None:
            return SpecialtyPrediction(success=False, error="Bi-LSTM model artifacts not found.")
        try:
            from tensorflow.keras.preprocessing.sequence import pad_sequences

            metadata = load_metadata()
            max_len = DEFAULT_BILSTM_MAX_SEQ_LEN
            try:
                max_len = metadata["components"]["specialty_classification"]["bilstm_model"]["max_seq_len"]
            except Exception:
                pass

            seq = tokenizer.texts_to_sequences([cleaned])
            padded = pad_sequences(seq, maxlen=max_len, padding="post", truncating="post")
            probs = model.predict(padded, verbose=0)[0]
            pred_idx = int(probs.argmax())
            label = label_encoder.inverse_transform([pred_idx])[0]
            confidence = round(float(probs[pred_idx]) * 100, 1)

            return SpecialtyPrediction(label=str(label), confidence=confidence, model_used="bilstm", success=True)
        except Exception as e:
            return SpecialtyPrediction(success=False, error=f"Classification failed: {e}")


# ---------------------------------------------------------------------------
# Secondary medical-text classifier (independent task, independent label space)
# ---------------------------------------------------------------------------

@st.cache_resource(show_spinner=False)
def load_medtext_model():
    if not _path_exists("medical_text_classifier"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["medical_text_classifier"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_medtext_vectorizer():
    if not _path_exists("medical_text_tfidf"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["medical_text_tfidf"])
    except Exception:
        return None


@st.cache_resource(show_spinner=False)
def load_medtext_label_encoder():
    if not _path_exists("medical_text_label_encoder"):
        return None
    import joblib
    try:
        return joblib.load(MODEL_PATHS["medical_text_label_encoder"])
    except Exception:
        return None


def predict_medtext_category(raw_text: str) -> SpecialtyPrediction:
    """Optional secondary classification, only run if all three artifacts exist."""
    model = load_medtext_model()
    vectorizer = load_medtext_vectorizer()
    label_encoder = load_medtext_label_encoder()
    if model is None or vectorizer is None or label_encoder is None:
        return SpecialtyPrediction(success=False, error="Secondary classifier artifacts not found.")

    cleaned = clean_medical_text(raw_text)
    if not cleaned:
        return SpecialtyPrediction(success=False, error="Text could not be preprocessed.")

    try:
        vec = vectorizer.transform([cleaned])
        pred = model.predict(vec)
        label = label_encoder.inverse_transform(pred)[0]
        confidence = None
        if hasattr(model, "predict_proba"):
            try:
                probs = model.predict_proba(vec)[0]
                confidence = round(float(max(probs)) * 100, 1)
            except Exception:
                confidence = None
        return SpecialtyPrediction(label=str(label), confidence=confidence, model_used="medtext", success=True)
    except Exception as e:
        return SpecialtyPrediction(success=False, error=f"Secondary classification failed: {e}")
