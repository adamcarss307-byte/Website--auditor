# ============================================================
# One Dollar Audit
# Simple website technical auditing tool
# Built with Python + Flask
# ============================================================

import io
import re
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template_string, request, send_file
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

# ------------------------------------------------------------
# Flask application
# ------------------------------------------------------------

app = Flask(__name__)

# User-Agent used when requesting websites
USER_AGENT = (
    "Mozilla/5.0 (compatible; OneDollarAudit/1.0; +https://example.com)"
)

# Maximum request time in seconds
REQUEST_TIMEOUT = 15


# ============================================================
# Helper functions
# ============================================================

def normalize_url(url):
    """
    Makes sure the URL contains http:// or https://
    """

    url = url.strip()

    if not url:
        return None

    if not url.startswith(("http://", "https://")):
        url = "https://" + url

    return url


def calculate_score(data):
    """
    Calculates a simple technical score.

    Each check gives points:
    - HTTPS
    - Title
    - Meta description
    - H1
    - Canonical
    - Image ALT
    """

    score = 0

    # HTTPS
    if data["https"]:
        score += 15

    # Title
    if data["title"]:
        score += 20

    # Meta description
    if data["meta_description"]:
        score += 15

    # H1
    if data["h1_count"] == 1:
        score += 15
    elif data["h1_count"] > 1:
        score += 8

    # Canonical
    if data["canonical"]:
        score += 15

    # Images ALT
    if data["image_count"] == 0:
        score += 20
    elif data["images_missing_alt"] == 0:
        score += 20
    else:
        ratio = (
            data["images_missing_alt"] / data["image_count"]
        )

        if ratio <= 0.10:
            score += 15
        elif ratio <= 0.30:
            score += 10
        elif ratio <= 0.50:
            score += 5

    return min(score, 100)


def create_problems(data):
    """
    Converts audit findings into human-readable problems.
    """

    problems = []

    if not data["https"]:
        problems.append({
            "problem": "HTTPS is not detected",
            "solution": "Install an SSL certificate and force HTTPS.",
            "priority": "High",
        })

    if not data["title"]:
        problems.append({
            "problem": "Missing page title",
            "solution": "Add a unique and descriptive <title> tag.",
            "priority": "High",
        })

    if not data["meta_description"]:
        problems.append({
            "problem": "Missing meta description",
            "solution": "Add a relevant meta description for the page.",
            "priority": "Medium",
        })

    if data["h1_count"] == 0:
        problems.append({
            "problem": "No H1 heading found",
            "solution": "Add one clear H1 describing the main topic of the page.",
            "priority": "Medium",
        })

    elif data["h1_count"] > 1:
        problems.append({
            "problem": "Multiple H1 headings found",
            "solution": "Review the headings and normally keep one main H1.",
            "priority": "Low",
        })

    if not data["canonical"]:
        problems.append({
            "problem": "Canonical URL not detected",
            "solution": "Add a correct canonical link element.",
            "priority": "Medium",
        })

    if data["images_missing_alt"] > 0:
        problems.append({
            "problem": (
                f'{data["images_missing_alt"]} of '
                f'{data["image_count"]} images are missing ALT text'
            ),
            "solution": (
                "Add meaningful ALT text to informative images. "
                "Use alt=\"\" for purely decorative images."
            ),
            "priority": "Medium",
        })

    # Page size warning
    if data["page_size_kb"] > 1000:
        problems.append({
            "problem": f'Large page size: {data["page_size_kb"]} KB',
            "solution": (
                "Compress images, minify assets and remove unnecessary "
                "resources."
            ),
            "priority": "Medium",
        })
    # Noindex warning
    if data["noindex"]:
        problems.append({
            "problem": "Page has a noindex directive",
            "solution": (
                "Remove the noindex directive if you want search engines "
                "to index this page."
            ),
            "priority": "High",
        })
    return problems


def run_audit(url):
    """
    Downloads the website and performs the technical audit.
    """

    url = normalize_url(url)

    if not url:
        raise ValueError("Please enter a valid URL.")

    headers = {
        "User-Agent": USER_AGENT
    }

    response = requests.get(
        url,
        headers=headers,
        timeout=REQUEST_TIMEOUT,
        allow_redirects=True,
    )

    html = response.text

    soup = BeautifulSoup(html, "html.parser")
    html = response.text

    soup = BeautifulSoup(html, "html.parser")

    # Check Robots.txt
    base_url = f"{urlparse(response.url).scheme}://{urlparse(response.url).netloc}"
    robots_url = base_url + "/robots.txt"

    try:
        robots_response = requests.get(
            robots_url,
            headers=headers,
            timeout=1,
        )
        robots_exists = robots_response.status_code == 200
    except requests.RequestException:
        robots_exists = False

    # Check Sitemap.xml
    sitemap_url = base_url + "/sitemap.xml"

    try:
        sitemap_response = requests.get(
            sitemap_url,
            headers=headers,
            timeout=1,
        )
        sitemap_exists = sitemap_response.status_code == 200
    except requests.RequestException:
        sitemap_exists = False

    # Check Schema / Structured Data
    schema_count = len(
        soup.find_all(
            lambda tag: tag.name == "script"
            and tag.get("type", "").lower()
            == "application/ld+json"
        )
    )
    # --------------------------------------------------------
    # Basic page information
    # --------------------------------------------------------

    title_tag = soup.find("title")

    title = ""
    if title_tag:
        title = title_tag.get_text(strip=True)

    meta_description_tag = soup.find(
        "meta",
        attrs={"name": re.compile("^description$", re.I)}
    )

    meta_description = ""

    if meta_description_tag:
        meta_description = (
            meta_description_tag.get("content", "").strip()
        )

    # --------------------------------------------------------
    # Headings
    # --------------------------------------------------------

    h1_count = len(soup.find_all("h1"))
    h2_count = len(soup.find_all("h2"))

    # --------------------------------------------------------
    # Images
    # --------------------------------------------------------

    images = soup.find_all("img")

    image_count = len(images)

    images_missing_alt = 0

    for image in images:
        # Missing ALT attribute
        if not image.has_attr("alt"):
            images_missing_alt += 1

    # --------------------------------------------------------
    # Canonical
    # --------------------------------------------------------

    canonical_tag = soup.find(
        "link",
        attrs={"rel": lambda value: value and "canonical" in value}
    )

    canonical = canonical_tag is not None
    #  --------------------------------------------------------
    # Noindex
    # --------------------------------------------------------

    robots_meta = soup.find(
        "meta",
        attrs={"name": re.compile("^robots$", re.I)}
    )

    noindex = False

    if robots_meta:
        robots_content = robots_meta.get("content", "").lower()
        if "noindex" in robots_content:
            noindex = True
    # --------------------------------------------------------
    # HTTPS
    # --------------------------------------------------------

    https = response.url.lower().startswith("https://")

    # --------------------------------------------------------
    # Page size
    # --------------------------------------------------------

    page_size_bytes = len(response.content)
    page_size_kb = round(page_size_bytes / 1024, 2)

    css_count = len(
        soup.find_all(
            "link",
            rel=lambda value: value and "stylesheet" in value
        )
    )

    js_count = len(
        soup.find_all("script", src=True)
    )

    resource_count = image_count + css_count + js_count

    if page_size_kb < 500 and resource_count < 50:
        page_weight = "Light"
    elif page_size_kb < 1500 and resource_count < 150:
        page_weight = "Medium"
    else:
        page_weight = "Heavy"

    # --------------------------------------------------------
    # Create audit data
    # --------------------------------------------------------

    data = {
        "requested_url": url,
        "final_url": response.url,
        "status_code": response.status_code,
        "https": https,
        "title": title,
        "meta_description": meta_description,
        "h1_count": h1_count,
        "h2_count": h2_count,
        "image_count": image_count,
        "images_missing_alt": images_missing_alt,
        "canonical": canonical,
        "noindex": noindex,
        "page_size_bytes": page_size_bytes,      
        "page_size_kb": page_size_kb,
        "css_count": css_count,
        "js_count": js_count,
        "resource_count": resource_count,
        "page_weight": page_weight,
        "robots_exists": robots_exists,
        "sitemap_exists": sitemap_exists,
        "schema_count": schema_count,
    }


    # Calculate score
    data["score"] = calculate_score(data)

    # Generate problems
    data["problems"] = create_problems(data)

    return data


# ============================================================
# HTML interface
# ============================================================

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">

<head>
    <meta charset="UTF-8">

    <meta
        name="viewport"
        content="width=device-width, initial-scale=1.0"
    >

    <title>One Dollar Audit</title>

    <style>

        * {
            box-sizing: border-box;
        }

        body {
            margin: 0;
            font-family: Arial, sans-serif;
            background: #f4f8f7;
            color: #17202a;
        }

        .header {
            background: linear-gradient(
                135deg,
                #008f5a,
                #0066cc
            );

            color: white;
            padding: 22px 20px;
            text-align: center;
        }

        .logo {
            font-size: 24px;
            font-weight: bold;
        }

        .container {
            width: 92%;
            max-width: 900px;
            margin: 40px auto;
        }

        .hero {
            background: white;
            padding: 45px 25px;
            border-radius: 18px;
            text-align: center;
            box-shadow: 0 8px 30px rgba(0,0,0,0.08);
        }

        .hero h1 {
            font-size: 38px;
            margin-bottom: 12px;
        }

        .hero p {
            color: #65727e;
            font-size: 17px;
        }

        .audit-form {
            margin-top: 30px;
            display: flex;
            gap: 10px;
        }

        .audit-form input {
            flex: 1;
            padding: 16px;
            border: 1px solid #d7dfe5;
            border-radius: 10px;
            font-size: 16px;
        }

        .audit-form button {
            border: none;
            background: #008f5a;
            color: white;
            padding: 16px 22px;
            border-radius: 10px;
            font-weight: bold;
            cursor: pointer;
        }

        .audit-form button:hover {
            background: #007449;
        }

        .error {
            margin-top: 20px;
            padding: 15px;
            background: #ffe9e9;
            color: #a00000;
            border-radius: 10px;
        }

        .result {
            margin-top: 30px;
        }

        .score-card {
            background: white;
            padding: 30px;
            border-radius: 16px;
            text-align: center;
            box-shadow: 0 6px 20px rgba(0,0,0,0.06);
        }

        .score {
            font-size: 65px;
            font-weight: bold;
            color: #008f5a;
        }

        .grid {
            display: grid;
            grid-template-columns: repeat(
                auto-fit,
                minmax(220px, 1fr)
            );

            gap: 15px;
            margin-top: 20px;
        }

        .card {
            background: white;
            padding: 20px;
            border-radius: 14px;
            box-shadow: 0 5px 18px rgba(0,0,0,0.05);
        }

        .card strong {
            display: block;
            margin-bottom: 8px;
        }

        .problems {
            margin-top: 25px;
        }

        .problem {
            background: white;
            padding: 20px;
            border-radius: 12px;
            margin-bottom: 12px;
            border-left: 5px solid #0066cc;
        }

        .priority {
            font-size: 13px;
            font-weight: bold;
            color: #0066cc;
        }

        .pdf-button {
            display: inline-block;
            margin-top: 25px;
            background: #0066cc;
            color: white;
            text-decoration: none;
            padding: 15px 25px;
            border-radius: 10px;
            font-weight: bold;
        }

        @media (max-width: 650px) {

            .hero h1 {
                font-size: 30px;
            }

            .audit-form {
                flex-direction: column;
            }

            .audit-form button {
                width: 100%;
            }
        }

    </style>
</head>

<body>

    <header class="header">
        <div class="logo">
            One Dollar Audit
        </div>
    </header>

    <main class="container">

        <section class="hero">

            <h1>
                One Dollar Audit Your Site
            </h1>

            <p>
                Discover important technical problems
                affecting your website.
            </p>

            <form
                class="audit-form"
                method="POST"
                action="/audit"
            >

                <input
                    type="url"
                    name="url"
                    placeholder="https://example.com"
                    required
                >

                <button type="submit">
                    Audit for $1
                </button>

            </form>

            {% if error %}

                <div class="error">
                    {{ error }}
                </div>

            {% endif %}

        </section>


        {% if data %}

        <section class="result">

            <div class="score-card">

                <div>
                    Technical Score
                </div>

                <div class="score">
                    {{ data.score }}/100
                </div>

                <div>
                    {{ data.final_url }}
                </div>

            </div>


            <div class="grid">

                <div class="card">
                    <strong>HTTP Status</strong>
                    {{ data.status_code }}
                </div>

                <div class="card">
                    <strong>HTTPS</strong>
                    {% if data.https %}
                        Yes
                    {% else %}
                        No
                    {% endif %}
                </div>

                <div class="card">
                    <strong>Title</strong>
                    {% if data.title %}
                        Found
                    {% else %}
                        Missing
                    {% endif %}
                </div>

                <div class="card">
                    <strong>Meta Description</strong>
                    {% if data.meta_description %}
                        Found
                    {% else %}
                        Missing
                    {% endif %}
                </div>

                <div class="card">
                    <strong>Images</strong>
                    {{ data.image_count }}
                </div>

                <div class="card">
                    <strong>Missing ALT</strong>
                    {{ data.images_missing_alt }}
                </div>

                <div class="card">
                    <strong>Page Size</strong>
                    {{ data.page_size_kb }} KB
                </div>
                <div class="card">
                    <strong>Page Weight</strong>
                    {{ data.page_weight }}
                </div>


                <div class="card">
                    <strong>H1 Count</strong>
                    {{ data.h1_count }}
                </div>

            </div>


            <div class="problems">

                <h2>
                    Detected Problems
                </h2>

                {% if data.problems %}

                    {% for problem in data.problems %}

                        <div class="problem">

                            <strong>
                                {{ problem.problem }}
                            </strong>

                            <p>
                                {{ problem.solution }}
                            </p>

                            <span class="priority">
                                Priority:
                                {{ problem.priority }}
                            </span>

                        </div>

                    {% endfor %}

                {% else %}

                    <div class="card">
                        No major problems detected.
                    </div>

                {% endif %}

            </div>


            <a
                class="pdf-button"
                href="/report"
            >
                Download PDF Report
            </a>

        </section>

        {% endif %}

    </main>

</body>
</html>
"""


# ============================================================
# Routes
# ============================================================

@app.route("/", methods=["GET"])
def home():
    """
    Displays the homepage.
    """

    return render_template_string(
        HTML_PAGE,
        data=None,
        error=None
    )


@app.route("/audit", methods=["POST"])
def audit():
    """
    Runs the audit after the user submits a URL.
    """

    url = request.form.get("url", "").strip()

    try:
        data = run_audit(url)

        # Save the latest audit temporarily in Flask's config.
        # This is fine for a prototype.
        app.config["LAST_AUDIT"] = data

        return render_template_string(
            HTML_PAGE,
            data=data,
            error=None
        )

    except requests.exceptions.RequestException as error:

        return render_template_string(
            HTML_PAGE,
            data=None,
            error=f"Could not access this website: {error}"
        )

    except Exception as error:

        return render_template_string(
            HTML_PAGE,
            data=None,
            error=f"Audit error: {error}"
        )


@app.route("/report", methods=["GET"])
def report():
    """
    Generates the PDF report from the latest audit.
    """

    data = app.config.get("LAST_AUDIT")

    if not data:
        return "No audit available.", 404

    pdf_buffer = io.BytesIO()

    document = SimpleDocTemplate(
        pdf_buffer,
        pagesize=A4,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=24,
        textColor=colors.HexColor("#0066cc"),
        spaceAfter=10,
    )

    subtitle_style = ParagraphStyle(
        "Subtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=11,
        textColor=colors.HexColor("#65727e"),
        spaceAfter=20,
    )

    story = []

    # --------------------------------------------------------
    # PDF Header
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "ONE DOLLAR AUDIT",
            title_style
        )
    )

    story.append(
        Paragraph(
            "Professional Website Technical Audit",
            subtitle_style
        )
    )

    story.append(
        Paragraph(
            f"<b>Website:</b> {data['final_url']}",
            styles["Normal"]
        )
    )

    story.append(
        Paragraph(
            f"<b>Generated:</b> "
            f"{datetime.now().strftime('%Y-%m-%d %H:%M')}",
            styles["Normal"]
        )
    )

    story.append(Spacer(1, 20))

    # --------------------------------------------------------
    # Score
    # --------------------------------------------------------

    story.append(
        Paragraph(
            f"<b>Technical Score: "
            f"{data['score']}/100</b>",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 15))

    # --------------------------------------------------------
    # Technical data
    # --------------------------------------------------------

    technical_data = [
        ["Check", "Result"],

        ["HTTP Status", str(data["status_code"])],

        [
            "HTTPS",
            "Yes" if data["https"] else "No"
        ],

        [
            "Title",
            "Found" if data["title"] else "Missing"
        ],

        [
            "Meta Description",
            "Found"
            if data["meta_description"]
            else "Missing"
        ],

        [
            "H1 Count",
            str(data["h1_count"])
        ],

        [
            "Images",
            str(data["image_count"])
        ],

        [
            "Images Missing ALT",
            str(data["images_missing_alt"])
        ],

        [
            "Page Size",
            f"{data['page_size_kb']} KB"
        ],

        [
            "Canonical",
            "Found" if data["canonical"] else "Missing"
        ],
    ]

    table = Table(
        technical_data,
        colWidths=[220, 250]
    )

    table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#0066cc")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.HexColor("#d7dfe5")
            ),

            (
                "PADDING",
                (0, 0),
                (-1, -1),
                8
            ),
        ])
    )

    story.append(table)

    story.append(Spacer(1, 25))

    # --------------------------------------------------------
    # Problems and solutions
    # --------------------------------------------------------

    story.append(
        Paragraph(
            "Problems & Recommended Solutions",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 10))

    if data["problems"]:

        for item in data["problems"]:

            story.append(
                Paragraph(
                    f"<b>{item['problem']}</b>",
                    styles["Heading3"]
                )
            )

            story.append(
                Paragraph(
                    f"<b>Priority:</b> "
                    f"{item['priority']}",
                    styles["Normal"]
                )
            )

            story.append(
                Paragraph(
                    f"<b>Recommended solution:</b> "
                    f"{item['solution']}",
                    styles["Normal"]
                )
            )

            story.append(Spacer(1, 12))

    else:

        story.append(
            Paragraph(
                "No major technical problems were detected.",
                styles["Normal"]
            )
        )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "This automated audit provides technical observations "
            "based on the accessible HTML page. Additional analysis "
            "may be required for complete SEO, performance and "
            "business evaluation.",
            styles["Normal"]
        )
    )

    # Build PDF
    document.build(story)

    pdf_buffer.seek(0)

    filename = "one_dollar_audit_report.pdf"

    return send_file(
        pdf_buffer,
        as_attachment=True,
        download_name=filename,
        mimetype="application/pdf"
    )


# ============================================================
# Run application
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
