"""
Medical entity extraction using the saved spaCy NER model.

The entity labels displayed to the user are whatever the loaded model
actually supports (model.pipe_labels / model.get_pipe("ner").labels) --
nothing is hardcoded, so the UI adapts automatically to the trained model's
label set. A best-effort grouping into common display buckets (Diseases,
Medications, Symptoms, Tests/Procedures, Other) is applied only for layout
purposes; it never invents a label the model didn't predict.
"""

from collections import Counter
from dataclasses import dataclass, field
from typing import Optional

import streamlit as st

from src.config import MODEL_PATHS

# Best-effort keyword grouping for display purposes only. If a label doesn't
# match any group below it is shown under "Other" -- nothing is dropped.
_GROUP_KEYWORDS = {
    "Diseases / Conditions": ["disease", "condition", "diagnosis", "disorder", "syndrome", "problem"],
    "Medications": ["drug", "medication", "med", "treatment", "chemical"],
    "Symptoms": ["symptom", "sign"],
    "Tests / Procedures": ["test", "procedure", "lab", "exam"],
}


@dataclass
class EntityResult:
    success: bool = False
    error: Optional[str] = None
    entities: list = field(default_factory=list)          # list of (text, label, start, end)
    counts_by_label: dict = field(default_factory=dict)    # {label: Counter(entity_text -> count)}
    grouped: dict = field(default_factory=dict)             # {display_group: Counter(...)}
    available_labels: list = field(default_factory=list)


def _model_path_exists() -> bool:
    return MODEL_PATHS["ner_model"].exists()


@st.cache_resource(show_spinner=False)
def load_ner_model():
    """Load the saved spaCy NER model, or None if it isn't present/loadable."""
    if not _model_path_exists():
        return None
    try:
        import spacy
        return spacy.load(str(MODEL_PATHS["ner_model"]))
    except Exception:
        return None


def _group_for_label(label: str) -> str:
    lower = label.lower()
    for group, keywords in _GROUP_KEYWORDS.items():
        if any(k in lower for k in keywords):
            return group
    return "Other"


def extract_entities(raw_text: str) -> EntityResult:
    """
    Run the NER model over the ORIGINAL (uncleaned) extracted text -- entity
    boundaries are character-accurate only against unmodified text, matching
    how the model was trained (Section 12 of the training notebook keeps
    original casing/text for offset calculation).
    """
    model = load_ner_model()
    if model is None:
        return EntityResult(success=False, error="Model artifact not found. Please place the trained NER model in the models/ directory.")

    if not raw_text or not raw_text.strip():
        return EntityResult(success=False, error="No text available for entity extraction.")

    try:
        doc = model(raw_text)
    except Exception as e:
        return EntityResult(success=False, error=f"Entity extraction failed: {e}")

    entities = [(ent.text, ent.label_, ent.start_char, ent.end_char) for ent in doc.ents]

    counts_by_label = {}
    for text, label, _, _ in entities:
        counts_by_label.setdefault(label, Counter())[text] += 1

    grouped = {}
    for label, counter in counts_by_label.items():
        group = _group_for_label(label)
        grouped.setdefault(group, Counter())
        grouped[group].update(counter)

    try:
        available_labels = list(model.get_pipe("ner").labels)
    except Exception:
        available_labels = list(counts_by_label.keys())

    return EntityResult(
        success=True,
        entities=entities,
        counts_by_label=counts_by_label,
        grouped=grouped,
        available_labels=available_labels,
    )


def highlight_entities_html(raw_text: str, entities: list) -> str:
    """
    Build simple HTML with <mark> spans around recognized entities, colored
    by a stable hash of the label. Falls back gracefully if entities is empty.
    """
    import html

    if not entities:
        return f"<div>{html.escape(raw_text)}</div>"

    # Sort by start offset, then walk through the text inserting marks.
    sorted_ents = sorted(entities, key=lambda e: e[2])
    pieces = []
    cursor = 0
    palette = ["#DCEEFB", "#DFF5EE", "#FDF1DC", "#FBE3E1", "#EAE6FB", "#E6F4EA"]

    label_colors = {}
    for _, label, _, _ in sorted_ents:
        if label not in label_colors:
            label_colors[label] = palette[len(label_colors) % len(palette)]

    for text, label, start, end in sorted_ents:
        if start < cursor:
            continue  # skip overlapping spans
        pieces.append(html.escape(raw_text[cursor:start]))
        color = label_colors.get(label, "#EFEFEF")
        span_text = html.escape(raw_text[start:end])
        pieces.append(
            f'<mark style="background-color:{color}; padding:1px 3px; border-radius:4px;" '
            f'title="{html.escape(label)}">{span_text}</mark>'
        )
        cursor = end

    pieces.append(html.escape(raw_text[cursor:]))
    return "<div style='line-height:1.8;'>" + "".join(pieces) + "</div>"
