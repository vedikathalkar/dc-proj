"""Analyze Report page — upload, extract, preprocess, classify."""

from datetime import datetime

import streamlit as st

from src.config import ALLOWED_EXTENSIONS
from src.document_processor import process_uploaded_file, extract_ocr_text
from src.preprocessing import text_stats
from src.classifier import predict_specialty
from src.ner import extract_entities
from src import database
from src.report_generator import build_text_report, build_pdf_report


def _reset_analysis():
    for key in ["extracted_text", "extraction_method", "analysis_result", "current_filename"]:
        st.session_state.pop(key, None)


def render():
    st.markdown("## 📄 Analyze Report")
    st.caption("Upload a medical report and run AI-assisted text extraction, classification, and entity extraction.")

    uploaded_file = st.file_uploader(
        "Upload Medical Report",
        type=ALLOWED_EXTENSIONS,
        help="Supported formats: PDF, DOCX, TXT",
    )

    if uploaded_file is None:
        st.info("Upload a PDF, DOCX, or TXT file to begin.")
        return

    if st.session_state.get("current_filename") != uploaded_file.name:
        _reset_analysis()
        st.session_state["current_filename"] = uploaded_file.name

    size_kb = len(uploaded_file.getvalue()) / 1024
    st.markdown(
        f"""
        <div class="info-strip">
            <b>Filename:</b> {uploaded_file.name} &nbsp;|&nbsp;
            <b>File type:</b> {uploaded_file.type or uploaded_file.name.split('.')[-1].upper()} &nbsp;|&nbsp;
            <b>File size:</b> {size_kb:.1f} KB
        </div>
        """,
        unsafe_allow_html=True,
    )

    analyze_clicked = st.button("🔍 Analyze Report", type="primary")

    if analyze_clicked:
        with st.spinner("Extracting text..."):
            result = process_uploaded_file(uploaded_file)

        if not result.success and not result.needs_ocr_prompt:
            st.error(f"⚠️ {result.error or 'Could not extract text from this file.'}")
            return

        if result.needs_ocr_prompt:
            st.warning(
                "Little or no extractable text was found in this PDF — it may be a scanned document. "
                "You can try OCR (Optical Character Recognition) below."
            )
            st.session_state["pending_ocr_file"] = uploaded_file
            if not result.text:
                return

        st.session_state["extracted_text"] = result.text
        st.session_state["extraction_method"] = result.method

    # Optional OCR trigger, shown if flagged above
    if st.session_state.get("pending_ocr_file") is not None:
        if st.button("🔎 Run OCR on this document"):
            with st.spinner("Running OCR — this can take a little while..."):
                ocr_result = extract_ocr_text(st.session_state["pending_ocr_file"].getvalue(), is_pdf=True)
            if ocr_result.success:
                st.session_state["extracted_text"] = ocr_result.text
                st.session_state["extraction_method"] = "ocr"
                st.session_state["pending_ocr_file"] = None
                st.success("OCR completed.")
            else:
                st.error(f"⚠️ {ocr_result.error or 'OCR failed.'}")

    extracted_text = st.session_state.get("extracted_text")
    if not extracted_text:
        return

    st.markdown("### Extracted Text")
    st.markdown(f'<div class="text-scroll-box">{extracted_text}</div>', unsafe_allow_html=True)

    stats = text_stats(extracted_text)
    c1, c2, c3 = st.columns(3)
    c1.metric("Word Count", stats["word_count"])
    c2.metric("Character Count", stats["char_count"])
    c3.metric("Est. Reading Time", f"{stats['reading_minutes']} min")

    st.divider()

    # Run classification + NER once, cache in session state until the file changes
    if "analysis_result" not in st.session_state:
        with st.spinner("Running classification and entity extraction..."):
            pred = predict_specialty(extracted_text)
            ner_result = extract_entities(extracted_text)

        st.session_state["analysis_result"] = {
            "filename": uploaded_file.name,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
            "prediction": pred.label,
            "confidence": pred.confidence,
            "model_used": pred.model_used,
            "prediction_error": pred.error,
            "entities": ner_result.entities,
            "counts_by_label": ner_result.counts_by_label,
            "grouped_entities": ner_result.grouped,
            "ner_error": ner_result.error,
            "word_count": stats["word_count"],
            "char_count": stats["char_count"],
            "entity_count": len(ner_result.entities),
        }

        # Log to history (lightweight — no full text by default)
        summary = (
            f"Predicted: {pred.label or 'N/A'}; "
            f"Entities: {len(ner_result.entities)}; "
            f"Words: {stats['word_count']}"
        )
        database.add_report(
            filename=uploaded_file.name,
            prediction=pred.label,
            confidence=pred.confidence,
            entity_count=len(ner_result.entities),
            word_count=stats["word_count"],
            summary=summary,
            full_text=extracted_text,
        )

    analysis = st.session_state["analysis_result"]

    st.markdown("### 🤖 AI Classification")
    if analysis["prediction"]:
        conf_display = f"{analysis['confidence']:.1f}%" if analysis["confidence"] is not None else "Confidence score unavailable."
        st.markdown(
            f"""
            <div class="result-card">
                <div class="result-label">Predicted Specialty</div>
                <div class="result-value">{analysis['prediction']}</div>
                <div class="result-label">Confidence</div>
                <div class="result-confidence">{conf_display}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.warning(f"⚠️ {analysis.get('prediction_error') or 'Classification unavailable.'}")

    st.markdown("### 🧬 Entity Snapshot")
    if analysis["grouped_entities"]:
        cols = st.columns(min(4, len(analysis["grouped_entities"])) or 1)
        for i, (group, counter) in enumerate(analysis["grouped_entities"].items()):
            with cols[i % len(cols)]:
                st.metric(group, sum(counter.values()))
        st.caption("See the **🧬 Medical Entities** page for the full breakdown.")
    else:
        st.info(f"ℹ️ {analysis.get('ner_error') or 'No entities detected.'}")

    st.markdown("### 📋 Report Summary")
    st.markdown(
        f"""
        <div class="section-card">
        <b>Report Overview</b><br>
        Predicted specialty: {analysis['prediction'] or 'N/A'}<br>
        Number of entities detected: {analysis['entity_count']}<br>
        Number of words: {analysis['word_count']}<br>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption(
        "This summary reflects only information extracted directly from the uploaded report. "
        "It is not a diagnosis and should not be treated as medical advice."
    )

    st.divider()
    st.markdown("### ⬇️ Download Analysis")
    pdf_bytes = build_pdf_report(analysis)
    if pdf_bytes:
        st.download_button(
            "Download Analysis (PDF)",
            data=pdf_bytes,
            file_name=f"{analysis['filename'].rsplit('.', 1)[0]}_analysis.pdf",
            mime="application/pdf",
        )
    else:
        text_report = build_text_report(analysis)
        st.download_button(
            "Download Analysis (TXT)",
            data=text_report,
            file_name=f"{analysis['filename'].rsplit('.', 1)[0]}_analysis.txt",
            mime="text/plain",
        )
