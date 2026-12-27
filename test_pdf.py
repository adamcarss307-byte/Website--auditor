from report_pdf import generate_pdf

audit_data = {
    "final_url": "https://example.com",
    "score": 83,
    "status_code": 200,
    "https": True,
    "title": True,
    "meta_description": True,
    "h1_count": 1,
    "h2_count": 5,
    "image_count": 20,
    "images_missing_alt": 2,
    "canonical": True,
    "links_found": 35,
    "page_size_bytes": 250000
}

ai_report = """Overall Assessment

The website has a good technical foundation.

Detected Problems

2 images are missing ALT attributes.

Recommended Fixes

Add descriptive ALT text to the affected images.
Optimize page assets when necessary."""

generate_pdf(
    audit_data,
    ai_report,
    "test_report.pdf"
)

print("PDF created successfully: test_report.pdf")
