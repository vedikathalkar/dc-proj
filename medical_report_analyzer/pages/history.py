"""Report History page — SQLite-backed local history."""

import streamlit as st

from src import database
from src.config import STORE_FULL_TEXT_IN_HISTORY


def render():
    st.markdown("## 📚 Report History")
    st.caption(
        "Locally stored analysis history."
        + (" Full report text is not stored by default." if not STORE_FULL_TEXT_IN_HISTORY else "")
    )

    rows = database.get_all_reports()

    if not rows:
        st.info("No analyses recorded yet. Analyze a report to start building history.")
        return

    for row in rows:
        with st.container():
            c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
            c1.markdown(f"**{row['filename']}**")
            c2.markdown(row.get("prediction") or "—")
            c3.markdown(row.get("uploaded_at", ""))
            if c4.button("🗑️", key=f"delete_{row['id']}", help="Delete this entry"):
                if database.delete_report(row["id"]):
                    st.rerun()

            with st.expander("View details"):
                st.write(f"**Entities detected:** {row.get('entity_count', 'N/A')}")
                st.write(f"**Word count:** {row.get('word_count', 'N/A')}")
                if row.get("confidence") is not None:
                    st.write(f"**Confidence:** {row['confidence']:.1f}%")
                st.write(f"**Summary:** {row.get('summary', '—')}")
                if row.get("full_text"):
                    st.text_area("Stored report text", row["full_text"], height=150, disabled=True, key=f"text_{row['id']}")
            st.divider()
