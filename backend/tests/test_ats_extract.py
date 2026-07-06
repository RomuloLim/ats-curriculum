from weasyprint import HTML

from app.services.ats.extract import extract_from_pdf


def test_single_column_with_right_aligned_dates_is_not_flagged():
    # Mirrors our own resume template: role/company on the left, a short
    # date on the right of the same line. This is a very common, ATS-safe
    # pattern and must not be mistaken for a two-column layout.
    html = """
    <html><body style="font-family: sans-serif; width: 600px;">
    <p>Experienced software engineer with a strong background in backend
    systems, distributed architectures, and developer tooling built over
    many years across several companies and industries.</p>
    <div style="display:flex; justify-content:space-between;">
      <span>Senior Engineer — Example Corp</span><span>2021 — Present</span>
    </div>
    <ul>
      <li>Reduced API latency by 35% by redesigning the caching layer used across the platform</li>
      <li>Led a team of 4 engineers delivering releases every single quarter without fail</li>
    </ul>
    <div style="display:flex; justify-content:space-between;">
      <span>Engineer — Another Corp</span><span>2018 — 2021</span>
    </div>
    <ul>
      <li>Built internal tools that streamlined the deployment process for the whole team</li>
    </ul>
    </body></html>
    """
    pdf_bytes = HTML(string=html).write_pdf()
    doc = extract_from_pdf(pdf_bytes)
    assert doc.likely_multi_column is False


def test_two_column_layout_is_flagged():
    paragraph = " ".join(["word"] * 40)
    html = f"""
    <html><body>
    <div style="display:flex;">
      <div style="width:45%; padding-right:5%;">
        <p>{paragraph}</p>
        <p>{paragraph}</p>
        <p>{paragraph}</p>
      </div>
      <div style="width:45%;">
        <p>{paragraph}</p>
        <p>{paragraph}</p>
        <p>{paragraph}</p>
      </div>
    </div>
    </body></html>
    """
    pdf_bytes = HTML(string=html).write_pdf()
    doc = extract_from_pdf(pdf_bytes)
    assert doc.likely_multi_column is True
