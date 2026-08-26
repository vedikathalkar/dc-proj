"""About Project page."""

import streamlit as st

from src.config import DISCLAIMER_LONG
from src.classifier import load_metadata


def render():
    st.markdown("## ℹ️ About Project")

    st.markdown(
        """
        <div class="section-card">
        <h4>Project</h4>
        <p>Medical Report Analyzer using NLP, Deep Learning and Data Analytics — an
        educational application that extracts information from uploaded medical
        reports, classifies them, extracts clinical entities, and presents
        analytical insights.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
        <h4>Technologies</h4>
        <ul>
            <li>Python, Streamlit</li>
            <li>NLP: spaCy, NLTK</li>
            <li>Machine Learning: scikit-learn</li>
            <li>Deep Learning: TensorFlow / Keras</li>
            <li>Document extraction: PyMuPDF, python-docx, Tesseract OCR</li>
            <li>Visualization: Plotly</li>
            <li>Storage: SQLite</li>
        </ul>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
        <h4>Methodology</h4>
        <p>Medical report → Text extraction → NLP preprocessing → Medical entity
        extraction → Classification → Analytics → Visualization</p>
        <p>All models used by this application were trained offline in a separate
        Kaggle notebook and are loaded here as static artifacts — this application
        never retrains or fine-tunes a model at runtime.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    metadata = load_metadata()
    if metadata:
        with st.expander("Model metadata (from training notebook)"):
            st.json(metadata)

    st.markdown(
        f"""
        <div class="section-card disclaimer-card">
        <h4>Disclaimer</h4>
        <p>{DISCLAIMER_LONG}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
