from pypdf import PdfReader

def extract_pdf_pages(path):
    """Return one record per PDF page, preserving the original 1-based page number."""
    reader = PdfReader(str(path))
    records = []
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = " ".join(text.split())
        if text:
            records.append({
                "text": text,
                "source": path.name,
                "page": page_num
            })
    return records
