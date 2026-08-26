"""Medical Entities page — organized entity tables + highlighted text."""

import pandas as pd
import streamlit as st

from src.ner import highlight_entities_html


def render():
    st.markdown("## 🧬 Medical Entities")

    analysis = st.session_state.get("analysis_result")
    extracted_text = st.session_state.get("extracted_text")

    if not analysis:
        st.info("Analyze a report first on the **📄 Analyze Report** page to see extracted entities here.")
        return

    if analysis.get("ner_error") and not analysis.get("grouped_entities"):
        st.warning(f"⚠️ {analysis['ner_error']}")
        return

    grouped = analysis.get("grouped_entities") or {}
    if not grouped:
        st.info("No entities were detected in this report.")
        return

    st.caption(f"Entity categories shown below are exactly the labels supported by the trained NER model — {analysis['entity_count']} total mentions detected.")

    for group, counter in grouped.items():
        st.markdown(f"### {group}")
        df = pd.DataFrame(
            [{"Entity": ent, "Occurrences": count} for ent, count in counter.most_common()]
        )
        st.dataframe(df, use_container_width=True, hide_index=True)

    st.divider()
    st.markdown("### Highlighted Report Text")
    st.caption("Recognized entities are highlighted inline (hover to see the entity label).")
    if extracted_text:
        html = highlight_entities_html(extracted_text, analysis.get("entities", []))
        st.markdown(f'<div class="text-scroll-box">{html}</div>', unsafe_allow_html=True)
