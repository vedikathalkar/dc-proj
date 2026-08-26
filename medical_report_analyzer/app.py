"""
Medical Report Analyzer — main entry point.

Run with:  streamlit run app.py

This file only wires together theme/CSS, sidebar navigation, session-state
initialization, and top-level error handling. Actual page content lives in
pages/*.py, and business logic lives in src/*.py — see README.md.
"""

import streamlit as st

from src.config import APP_TITLE, THEME
from src import database

st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


def inject_css():
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {THEME['background']};
        }}
        section[data-testid="stSidebar"] {{
            background-color: {THEME['card']};
            border-right: 1px solid {THEME['border']};
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: {THEME['text']} !important;
        }}
        p, span, label, div {{
            color: {THEME['text']};
        }}

        /* Buttons */
        .stButton > button, .stDownloadButton > button {{
            background-color: {THEME['primary']};
            color: #FFFFFF;
            border: none;
            border-radius: 10px;
            padding: 0.55em 1.2em;
            font-weight: 600;
        }}
        .stButton > button:hover, .stDownloadButton > button:hover {{
            background-color: {THEME['secondary']};
            color: #FFFFFF;
        }}

        /* Custom card components used across pages */
        .hero-card {{
            background: linear-gradient(135deg, #EAF2F8 0%, #E7F6F2 100%);
            border-radius: 18px;
            padding: 2.2em 2em;
            text-align: center;
            margin-bottom: 1.2em;
            border: 1px solid {THEME['border']};
        }}
        .hero-card h1 {{
            color: {THEME['primary']} !important;
            margin-bottom: 0.2em;
            font-size: 2.1em;
            letter-spacing: 0.5px;
        }}
        .hero-tagline {{
            color: {THEME['text_muted']};
            font-size: 1.05em;
        }}

        .section-card {{
            background-color: {THEME['card']};
            border: 1px solid {THEME['border']};
            border-radius: 14px;
            padding: 1.3em 1.5em;
            margin-bottom: 1em;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        }}

        .feature-card {{
            background-color: {THEME['card']};
            border: 1px solid {THEME['border']};
            border-radius: 14px;
            padding: 1.4em 1.2em;
            text-align: center;
            height: 100%;
            box-shadow: 0 1px 3px rgba(0,0,0,0.03);
        }}
        .feature-card h4 {{
            margin: 0.3em 0;
        }}
        .feature-card p {{
            color: {THEME['text_muted']};
            font-size: 0.92em;
        }}
        .feature-icon {{
            font-size: 1.8em;
        }}

        .info-strip {{
            background-color: #EEF3FA;
            border: 1px solid {THEME['border']};
            border-radius: 10px;
            padding: 0.7em 1em;
            margin-bottom: 1em;
            font-size: 0.92em;
        }}

        .text-scroll-box {{
            background-color: {THEME['card']};
            border: 1px solid {THEME['border']};
            border-radius: 12px;
            padding: 1em 1.2em;
            max-height: 320px;
            overflow-y: auto;
            font-size: 0.92em;
            line-height: 1.7;
            color: {THEME['text']};
            white-space: pre-wrap;
        }}

        .result-card {{
            background: linear-gradient(135deg, #EAF2F8 0%, #FFFFFF 100%);
            border: 1px solid {THEME['border']};
            border-radius: 16px;
            padding: 1.4em 1.6em;
            margin-bottom: 1em;
        }}
        .result-label {{
            color: {THEME['text_muted']};
            font-size: 0.85em;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-top: 0.4em;
        }}
        .result-value {{
            color: {THEME['primary']};
            font-size: 1.8em;
            font-weight: 700;
        }}
        .result-confidence {{
            color: {THEME['secondary']};
            font-size: 1.3em;
            font-weight: 600;
        }}

        .disclaimer-card {{
            background-color: #FBF3E4;
            border-color: {THEME['warning']};
        }}
        .disclaimer-footer {{
            text-align: center;
            color: {THEME['text_muted']};
            font-size: 0.85em;
            font-style: italic;
        }}

        [data-testid="stMetricValue"] {{
            color: {THEME['primary']};
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def init_session_state():
    defaults = {
        "extracted_text": None,
        "extraction_method": None,
        "analysis_result": None,
        "current_filename": None,
        "pending_ocr_file": None,
        "nav_target": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def main():
    inject_css()
    init_session_state()
    database.init_db()

    from pages import home, analyze, entities, analytics, history, about

    page_map = {
        "home": home,
        "analyze": analyze,
        "entities": entities,
        "analytics": analytics,
        "history": history,
        "about": about,
    }
    nav_labels = {
        "home": "🏠 Home",
        "analyze": "📄 Analyze Report",
        "entities": "🧬 Medical Entities",
        "analytics": "📊 Analytics",
        "history": "📚 Report History",
        "about": "ℹ️ About Project",
    }

    with st.sidebar:
        st.markdown(f"### 🏥 {APP_TITLE}")
        st.caption("AI-assisted medical text analysis")
        st.divider()

        if st.session_state.get("nav_target"):
            st.session_state["nav_selection"] = st.session_state["nav_target"]
            st.session_state["nav_target"] = None
        if "nav_selection" not in st.session_state:
            st.session_state["nav_selection"] = "home"

        selection = st.radio(
            "Navigation",
            options=list(nav_labels.keys()),
            format_func=lambda k: nav_labels[k],
            key="nav_selection",
            label_visibility="collapsed",
        )
        st.divider()
        st.caption("Reports are processed locally. Uploaded documents are not sent to any external API.")

    try:
        page_map[selection].render()
    except Exception as e:
        st.error("⚠️ Something went wrong while rendering this page.")
        with st.expander("Technical details (for developers)"):
            st.exception(e)


if __name__ == "__main__":
    main()
