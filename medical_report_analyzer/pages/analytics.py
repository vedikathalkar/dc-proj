"""Analytics page — light-themed dashboard with Plotly charts."""

import streamlit as st

from src import database
from src.analytics import (
    entity_type_distribution_chart,
    entity_frequency_chart,
    medical_category_distribution_chart,
    text_length_chart,
)


def render():
    st.markdown("## 📊 Analytics")

    analysis = st.session_state.get("analysis_result")
    history_rows = database.get_all_reports()

    if not analysis and not history_rows:
        st.info("Analyze at least one report to see analytics here.")
        return

    st.markdown("### Report Statistics")
    if analysis:
        grouped = analysis.get("grouped_entities") or {}
        cols = st.columns(5)
        cols[0].metric("Word Count", analysis.get("word_count", 0))
        cols[1].metric("Entity Count", analysis.get("entity_count", 0))
        cols[2].metric("Conditions", sum(grouped.get("Diseases / Conditions", {}).values()) if grouped else 0)
        cols[3].metric("Medications", sum(grouped.get("Medications", {}).values()) if grouped else 0)
        cols[4].metric("Tests / Procedures", sum(grouped.get("Tests / Procedures", {}).values()) if grouped else 0)
    else:
        st.info("Analyze a report on the **📄 Analyze Report** page to see live statistics here.")

    st.divider()

    charts_rendered = 0

    if analysis and analysis.get("counts_by_label"):
        c1, c2 = st.columns(2)
        fig1 = entity_type_distribution_chart(analysis["counts_by_label"])
        if fig1:
            with c1:
                st.plotly_chart(fig1, use_container_width=True)
                charts_rendered += 1
        fig2 = entity_frequency_chart(analysis["counts_by_label"])
        if fig2:
            with c2:
                st.plotly_chart(fig2, use_container_width=True)
                charts_rendered += 1

    if history_rows:
        fig3 = medical_category_distribution_chart(history_rows)
        if fig3:
            st.plotly_chart(fig3, use_container_width=True)
            charts_rendered += 1

    if analysis:
        avg_wc = None
        if history_rows:
            wcs = [r["word_count"] for r in history_rows if r.get("word_count")]
            avg_wc = (sum(wcs) / len(wcs)) if wcs else None
        fig4 = text_length_chart(analysis.get("word_count", 0), avg_wc)
        if fig4:
            st.plotly_chart(fig4, use_container_width=True)
            charts_rendered += 1

    if charts_rendered == 0:
        st.info("Not enough data yet to render charts.")
