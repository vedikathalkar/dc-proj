# Model artifacts go here

Copy the files produced by `Medical_Report_Analyzer_Training.ipynb`
(the Kaggle training notebook) directly into this folder:

```
models/
├── specialty_classifier.pkl
├── tfidf_vectorizer.pkl
├── label_encoder.pkl
├── bilstm_specialty_classifier.keras       (optional)
├── bilstm_tokenizer.pkl                    (optional, required with the above)
├── medical_ner_model/                      (a spaCy model directory, not a single file)
├── medical_text_classifier.pkl
├── medical_text_tfidf.pkl
├── medical_text_label_encoder.pkl
└── model_metadata.json
```

The application inspects this folder at runtime (see `src/config.py` for the
exact expected paths) and gracefully disables any feature whose artifacts
are missing — nothing here is required for the app to *start*, only for the
corresponding feature to work.
