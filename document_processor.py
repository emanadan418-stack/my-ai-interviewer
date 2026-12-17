"""Multi-format document extraction for PDFs, PowerPoint and Word files."""

import io

from pypdf import PdfReader


def _extract_pdf(file_obj) -> str:
    reader = PdfReader(file_obj)
    if reader.is_encrypted:
        raise Exception("This PDF is password-protected. Please upload an unlocked copy.")
    pages = [page.extract_text() or "" for page in reader.pages]
    text = "\n\n".join(pages).strip()
    if len(text) < 100:
        raise Exception(
            "No readable text found in this PDF. It may be a scanned image. "
            "Please upload a PDF where you can select and copy the text."
        )
    return text


def _extract_pptx(file_obj) -> str:
    try:
        from pptx import Presentation
    except ImportError:
        raise Exception("python-pptx is not installed. Run: pip install python-pptx")

    prs = Presentation(file_obj)
    parts = []
    for i, slide in enumerate(prs.slides, 1):
        slide_texts = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    line = " ".join(run.text for run in para.runs).strip()
                    if line:
                        slide_texts.append(line)
        if slide_texts:
            parts.append(f"[Slide {i}]\n" + "\n".join(slide_texts))
    text = "\n\n".join(parts).strip()
    if len(text) < 50:
        raise Exception("No text found in this PowerPoint file.")
    return text


def _extract_docx(file_obj) -> str:
    try:
        from docx import Document
    except ImportError:
        raise Exception("python-docx is not installed. Run: pip install python-docx")

    doc = Document(file_obj)
    paragraphs = [p.text.strip() for p in doc.paragraphs if p.text.strip()]
    # Also pull text from tables
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                cell_text = cell.text.strip()
                if cell_text:
                    paragraphs.append(cell_text)
    text = "\n\n".join(paragraphs).strip()
    if len(text) < 50:
        raise Exception("No text found in this Word document.")
    return text


def extract_document(uploaded_file, max_chars: int = 8000) -> str:
    """Extract text from an uploaded file (PDF, PPTX, DOCX/DOC).

    Returns up to max_chars of extracted text.
    Raises Exception with a user-readable message on failure.
    """
    name = getattr(uploaded_file, "name", "").lower()
    # Read bytes once so we can pass a seekable buffer to any library
    raw = uploaded_file.read()
    buf = io.BytesIO(raw)

    if name.endswith(".pdf"):
        text = _extract_pdf(buf)
    elif name.endswith((".pptx", ".ppt")):
        text = _extract_pptx(buf)
    elif name.endswith((".docx", ".doc")):
        text = _extract_docx(buf)
    else:
        raise Exception(
            f"Unsupported file type: {name}. Please upload a PDF, PPTX, or DOCX file."
        )

    return text[:max_chars]


def extract_multiple_documents(uploaded_files, max_chars_each: int = 4000) -> str:
    """Extract text from multiple uploaded files and concatenate them.

    Each file contributes up to max_chars_each characters.
    Returns combined text with file-name headers.
    """
    parts = []
    for f in uploaded_files:
        label = getattr(f, "name", "document")
        try:
            text = extract_document(f, max_chars=max_chars_each)
            parts.append(f"=== {label} ===\n{text}")
        except Exception as e:
            parts.append(f"=== {label} ===\n[Could not extract: {e}]")
    return "\n\n".join(parts)
