"""Home / landing page."""

import streamlit as st

from src.config import APP_TITLE, APP_TAGLINE, DISCLAIMER_SHORT


def render():
    st.markdown(
        f"""
        <div class="hero-card">
            <h1>🏥 {APP_TITLE.upper()}</h1>
            <p class="hero-tagline">{APP_TAGLINE}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown(
        """
        <div class="section-card">
        The system extracts relevant information from medical reports, analyzes
        clinical text, classifies the report, and presents analytical insights —
        helping you quickly understand what a report contains before deeper review.
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.write("")
    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">📝</div>
                <h4>Text Analysis</h4>
                <p>Extract and preprocess text from medical reports (PDF, DOCX, TXT).</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col2:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">🧬</div>
                <h4>Medical Entity Extraction</h4>
                <p>Identify relevant medical entities from clinical text using a trained NER model.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col3:
        st.markdown(
            """
            <div class="feature-card">
                <div class="feature-icon">📊</div>
                <h4>AI-Powered Analytics</h4>
                <p>Display classification results and analytical insights from your reports.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.write("")
    st.write("")
    _, mid, _ = st.columns([1, 1, 1])
    with mid:
        if st.button("📄 Analyze a Report", use_container_width=True, type="primary"):
            st.session_state["nav_target"] = "analyze"
            st.rerun()

    st.write("")
    st.markdown(f"<p class='disclaimer-footer'>{DISCLAIMER_SHORT}</p>", unsafe_allow_html=True)
