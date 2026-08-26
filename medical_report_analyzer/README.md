# Medical Report Analyzer

An educational NLP/AI web application that analyzes uploaded medical reports
and presents extracted information, text classification results, and
analytics — built with Streamlit.

> **This is an educational prototype.** It does not provide medical
> diagnosis, treatment recommendations, or professional medical advice.
> All predictions and extracted information are AI-generated and
> informational only.

---

## Features

- **Upload & extract** text from PDF, DOCX, and TXT medical reports (with
  optional Tesseract OCR for scanned PDFs).
- **Specialty / category classification** using whichever trained model
  (classical TF-IDF + Logistic Regression/SVM, or Bi-LSTM) performed best
  during training, per `models/model_metadata.json`.
- **Medical entity extraction** using a trained spaCy NER model, with
  results organized by whatever entity types the model actually supports.
- **Analytics dashboard** with interactive Plotly charts (entity
  distribution, frequency, category history, text-length stats).
- **Local, lightweight history** stored in SQLite — full report text is
  *not* persisted by default.
- **Downloadable analysis** as a PDF (or plain text if `reportlab` is
  unavailable).
- **Light, healthcare-inspired UI** — no dark themes, no fabricated results.

## Architecture

```
medical_report_analyzer/
├── app.py                      # Entry point: theme, sidebar nav, session state
├── pages/                      # UI pages (each exposes a render() function)
│   ├── home.py
│   ├── analyze.py
│   ├── entities.py
│   ├── analytics.py
│   ├── history.py
│   └── about.py
├── src/                        # Business logic, kept separate from UI
│   ├── config.py                # Centralized model paths, theme, constants
│   ├── document_processor.py    # PDF/DOCX/TXT/OCR extraction
│   ├── preprocessing.py         # Text cleaning — MUST match the training notebook
│   ├── classifier.py            # Model loading + specialty prediction
│   ├── ner.py                   # NER model loading + entity extraction
│   ├── analytics.py             # Plotly chart builders
│   ├── database.py              # SQLite history storage
│   └── report_generator.py      # Downloadable PDF/text report
├── models/                      # Trained artifacts go here (see models/README.md)
├── assets/                      # Icons/images (optional)
├── requirements.txt
└── README.md
```

The app never retrains a model — it only loads static artifacts produced by
the companion Kaggle training notebook
(`Medical_Report_Analyzer_Training.ipynb`).

## Dataset description

The models loaded by this app were trained on three independent datasets
(see the training notebook for full details):

1. **MTSamples (Medical Transcriptions)** → medical specialty classification.
2. **Clinical Documents on Syndromes/Disease** → medical Named Entity Recognition.
3. **Medical Text** → secondary medical text classification.

The three tasks are kept independent throughout — their datasets are never
merged, and their model artifacts are combined only at this application
layer.

## Model information

Model paths, and which specialty model is "active" (classical vs. Bi-LSTM),
are resolved automatically:

- If both classical and Bi-LSTM artifacts are present, the one with the
  higher recorded macro F1 in `models/model_metadata.json` is used.
- If only one path's artifacts are present, that one is used.
- If neither is present, the classification feature is disabled with a
  clear message rather than crashing or fabricating a result.

Confidence scores are only shown when the underlying model actually
produces one (e.g. `predict_proba`). Models without a calibrated
probability (e.g. `LinearSVC`) show **"Confidence score unavailable."**
instead of an invented number.

## Installation

```bash
# 1. Create and activate a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 2. Install Python dependencies
pip install -r requirements.txt

# 3. (Optional, for OCR) install the Tesseract OCR system binary
#    Debian/Ubuntu: sudo apt-get install tesseract-ocr
#    macOS:         brew install tesseract
#    Windows:       https://github.com/UB-Mannheim/tesseract/wiki

# 4. (Optional, for NER) spaCy's English base model, only if you plan to
#    retrain — the saved medical_ner_model/ folder from the training
#    notebook is self-contained.
```

## Placing model artifacts

Copy every file/folder produced by the Kaggle training notebook's
`/kaggle/working/models/` directory into this project's `models/` folder
(see `models/README.md` for the exact expected layout). The app inspects
this folder at runtime — any missing artifact simply disables the
corresponding feature with a friendly message.

## Running the application

```bash
streamlit run app.py
```

Then open the URL Streamlit prints (typically `http://localhost:8501`).

## Example workflow

1. Open the **📄 Analyze Report** page.
2. Upload a PDF, DOCX, or TXT medical report.
3. Click **Analyze Report** — text is extracted (with an OCR option offered
   for scanned PDFs with little/no extractable text).
4. Review the predicted specialty/category, confidence (if available), and
   entity snapshot.
5. Open **🧬 Medical Entities** for the full entity breakdown and
   highlighted text.
6. Open **📊 Analytics** for interactive charts.
7. Download the analysis as a PDF from the **Analyze Report** page.
8. Review past analyses on **📚 Report History**.

## Limitations

- Prediction quality is entirely dependent on the quality and coverage of
  the datasets used to train the underlying models (see the training
  notebook's own limitations section).
- Entity extraction is limited to whatever entity types the trained NER
  model supports — it does not invent categories.
- OCR quality depends on scan quality and the installed Tesseract engine.
- This tool performs **no clinical validation** and must not be used for
  real diagnostic or treatment decisions.

## Medical disclaimer

This application is an educational AI prototype. It does not provide
medical diagnosis, treatment recommendations, or professional medical
advice. All predictions and extracted information are AI-generated and
informational only, and should be independently verified by a qualified
professional.
