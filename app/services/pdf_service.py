import io
from flask import render_template, current_app

def generate_pdf_from_html(html_content: str) -> bytes:
    """
    Renders HTML string into PDF bytes using WeasyPrint.
    If WeasyPrint native libraries are missing in local dev,
    handles it cleanly so callers can detect or provide printable HTML.
    """
    try:
        from weasyprint import HTML
        pdf_file = io.BytesIO()
        HTML(string=html_content).write_pdf(pdf_file)
        return pdf_file.getvalue()
    except Exception as e:
        current_app.logger.warning(f"WeasyPrint PDF rendering unavailable: {e}")
        return None

def is_weasyprint_available() -> bool:
    try:
        import weasyprint
        return True
    except Exception:
        return False
