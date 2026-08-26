"""
Document text extraction.

extract_pdf_text(), extract_docx_text(), extract_txt_text() and
extract_ocr_text() are the reusable building blocks. process_uploaded_file()
is the single entry point pages/analyze.py calls: it detects the file type,
extracts text, and reports whether OCR is recommended.

All functions catch and report errors instead of raising, so a corrupted or
unreadable file never crashes the app.
"""

from dataclasses import dataclass, field
from typing import Optional

from src.config import PDF_MIN_TEXT_CHARS_BEFORE_OCR_PROMPT


@dataclass
class ExtractionResult:
    text: str = ""
    success: bool = False
    error: Optional[str] = None
    method: str = ""            # "pdf", "docx", "txt", "ocr"
    needs_ocr_prompt: bool = False
    warnings: list = field(default_factory=list)


def extract_pdf_text(file_bytes: bytes) -> ExtractionResult:
    """Extract text from a PDF using PyMuPDF (fitz)."""
    try:
        import fitz  # PyMuPDF
    except ImportError:
        return ExtractionResult(
            success=False,
            error="PyMuPDF (fitz) is not installed. Run: pip install pymupdf",
            method="pdf",
        )

    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as e:
        return ExtractionResult(success=False, error=f"Could not open PDF: {e}", method="pdf")

    try:
        pages_text = []
        for page in doc:
            pages_text.append(page.get_text("text"))
        text = "\n".join(pages_text).strip()
        doc.close()
    except Exception as e:
        return ExtractionResult(success=False, error=f"Error reading PDF pages: {e}", method="pdf")

    needs_ocr = len(text) < PDF_MIN_TEXT_CHARS_BEFORE_OCR_PROMPT
    return ExtractionResult(
        text=text,
        success=len(text) > 0,
        error=None if text else "No extractable text found in PDF.",
        method="pdf",
        needs_ocr_prompt=needs_ocr,
    )


def extract_docx_text(file_bytes: bytes) -> ExtractionResult:
    """Extract text from a DOCX file using python-docx."""
    try:
        import docx
        import io
    except ImportError:
        return ExtractionResult(
            success=False,
            error="python-docx is not installed. Run: pip install python-docx",
            method="docx",
        )

    try:
        document = docx.Document(io.BytesIO(file_bytes))
        paragraphs = [p.text for p in document.paragraphs]
        # also pull text out of any tables in the document
        for table in document.tables:
            for row in table.rows:
                for cell in row.cells:
                    if cell.text.strip():
                        paragraphs.append(cell.text)
        text = "\n".join(p for p in paragraphs if p.strip())
    except Exception as e:
        return ExtractionResult(success=False, error=f"Could not read DOCX file: {e}", method="docx")

    return ExtractionResult(
        text=text.strip(),
        success=len(text.strip()) > 0,
        error=None if text.strip() else "No extractable text found in DOCX.",
        method="docx",
    )


def extract_txt_text(file_bytes: bytes) -> ExtractionResult:
    """Extract text from a plain-text file, tolerating odd encodings."""
    for encoding in ("utf-8", "utf-16", "latin-1"):
        try:
            text = file_bytes.decode(encoding)
            return ExtractionResult(text=text.strip(), success=len(text.strip()) > 0, method="txt")
        except (UnicodeDecodeError, LookupError):
            continue
    return ExtractionResult(success=False, error="Could not decode text file with common encodings.", method="txt")


def extract_ocr_text(file_bytes: bytes, is_pdf: bool = True) -> ExtractionResult:
    """
    Run Tesseract OCR over a scanned PDF (rendered page-by-page as images)
    or an image file. Optional and only invoked when the user explicitly
    requests it, since OCR is comparatively expensive.
    """
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return ExtractionResult(
            success=False,
            error="OCR dependencies missing. Run: pip install pytesseract pillow",
            method="ocr",
        )

    try:
        if is_pdf:
            import fitz
            doc = fitz.open(stream=file_bytes, filetype="pdf")
            texts = []
            for page in doc:
                pix = page.get_pixmap(dpi=250)
                img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
                texts.append(pytesseract.image_to_string(img))
            doc.close()
            text = "\n".join(texts).strip()
        else:
            import io
            img = Image.open(io.BytesIO(file_bytes))
            text = pytesseract.image_to_string(img).strip()
    except pytesseract.TesseractNotFoundError:
        return ExtractionResult(
            success=False,
            error="Tesseract OCR engine is not installed on this system.",
            method="ocr",
        )
    except Exception as e:
        return ExtractionResult(success=False, error=f"OCR failed: {e}", method="ocr")

    return ExtractionResult(
        text=text,
        success=len(text) > 0,
        error=None if text else "OCR completed but no text was recognized.",
        method="ocr",
    )


def process_uploaded_file(uploaded_file) -> ExtractionResult:
    """
    Single entry point for pages/analyze.py. `uploaded_file` is a Streamlit
    UploadedFile object. Detects type from the filename extension and routes
    to the right extractor.
    """
    if uploaded_file is None:
        return ExtractionResult(success=False, error="No file uploaded.")

    filename = uploaded_file.name.lower()
    try:
        file_bytes = uploaded_file.getvalue()
    except Exception as e:
        return ExtractionResult(success=False, error=f"Could not read uploaded file: {e}")

    if not file_bytes:
        return ExtractionResult(success=False, error="The uploaded file is empty.")

    if filename.endswith(".pdf"):
        return extract_pdf_text(file_bytes)
    elif filename.endswith(".docx"):
        return extract_docx_text(file_bytes)
    elif filename.endswith(".txt"):
        return extract_txt_text(file_bytes)
    else:
        return ExtractionResult(
            success=False,
            error="Unsupported file type. Please upload a PDF, DOCX, or TXT file.",
        )
