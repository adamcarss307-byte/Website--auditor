# ============================================================
# One Dollar Audit
# Simple website technical auditing tool
# Built with Python + Flask
# ============================================================

import io
import time
import csv
import os
import re
from datetime import datetime
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup
from flask import Flask, render_template_string, request, send_file, redirect, session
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
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-change-me")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin123")

@app.before_request
def require_login():
    if request.path.startswith(("/dashboard", "/builder", "/leads", "/add-lead", "/admin")):
        if not session.get("admin"):
            return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    error = ""
    if request.method == "POST":
        if request.form.get("password") == ADMIN_PASSWORD:
            session["admin"] = True
            return redirect("/dashboard")
        error = "Mot de passe incorrect"
    return f"""<!doctype html><html><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>Connexion</title>
    <style>body{{font-family:sans-serif;background:#eef3fa;display:grid;place-items:center;min-height:100vh;margin:0}}
    form{{background:#fff;padding:28px;border-radius:16px;width:min(92vw,360px);box-shadow:0 4px 18px #0f172a14}}
    input{{width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:10px;font-size:16px;box-sizing:border-box}}
    button{{width:100%;padding:14px;margin-top:14px;background:#075bd6;color:#fff;border:0;border-radius:10px;font-size:16px;font-weight:bold}}
    .err{{color:#e11d48}}</style></head><body>
    <form method="post"><h2>🔐 Espace admin</h2><p class="err">{error}</p>
    <input type="password" name="password" placeholder="Mot de passe" required>
    <button>Se connecter</button></form></body></html>"""

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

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

    for attempt in range(3):
        try:
            response = requests.get(url, headers=headers, timeout=REQUEST_TIMEOUT, allow_redirects=True)
            break
        except (requests.Timeout, requests.ConnectionError):
            if attempt == 2:
                raise
            time.sleep(2 * (attempt + 1))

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


    lower = html.lower()
    emails = [e for e in sorted(set(re.findall(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", lower)))
              if not e.endswith((".png",".jpg",".jpeg",".gif",".svg",".webp",".css",".js"))]
    tel_links = re.findall(r'href=["\']tel:([^"\']+)', lower)
    wa_links = re.findall(r'wa\.me/(\d{8,15})', lower)
    candidates = tel_links + ["+"+w for w in wa_links]
    for p in re.findall(r"\+\d[\d\s\-\(\)]{7,}\d|\(\d{3}\)\s*\d{3}[\s\-]\d{4}", html):
        digits = re.sub(r"\D", "", p)
        if 9 <= len(digits) <= 15:
            candidates.append(p.strip())
    def _valid_phone(p):
        d = re.sub(r"\D", "", p)
        return len(d) >= 9 and len(set(d[-8:])) > 2
    phones = sorted({c for c in candidates if _valid_phone(c)},
        key=lambda p: 0 if re.sub(r"\D","",p).lstrip("212").startswith(("6","7")) or re.sub(r"\D","",p).startswith(("06","07")) else 1)
    data["email"] = emails[0] if emails else ""
    data["phone"] = phones[0].strip() if phones else ""
    data["social"] = "Instagram" if "instagram.com" in lower else "Facebook" if "facebook.com" in lower else ""
    data["booking"] = any(w in lower for w in ["book now","booking","appointment","order online","whatsapp","wa.me"])
    data["mobile"] = 'name="viewport"' in lower

    # Calculate score
    technical = calculate_score(data)

    # Generate problems
    data["problems"] = create_problems(data)

    business_checks = [
        (bool(data["phone"]), 15, "No phone number found", "Add a clickable phone / WhatsApp button."),
        (bool(data["email"]), 10, "No email found", "Add a visible contact email."),
        (data["booking"], 15, "No booking / order / WhatsApp found", "Add online booking or WhatsApp ordering."),
        (bool(data["social"]), 10, "No social links found", "Link Instagram / Facebook."),
        (data["mobile"], 15, "Not mobile friendly", "Add responsive mobile design."),
    ]
    business_earned = 0
    for ok, points, problem, solution in business_checks:
        if ok:
            business_earned += points
        if not ok:
                        data["problems"].append({"problem": problem, "solution": solution, "priority": "High"})
    data["score"] = round(technical * 0.5 + business_earned / 65 * 50)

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
    return redirect("/dashboard")

@app.route("/classic", methods=["GET"])
def classic():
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
# LeadAudit Pro Dashboard
# ============================================================

def find_business_websites(city, category, limit=20):
    tags = {
        "dentist": ['"amenity"="dentist"'],
        "doctor": ['"amenity"="doctors"', '"amenity"="clinic"'],
        "restaurant": ['"amenity"="restaurant"'],
        "cafe": ['"amenity"="cafe"'],
        "hotel": ['"tourism"="hotel"'],
        "lawyer": ['"office"="lawyer"'],
        "salon": ['"shop"="hairdresser"', '"shop"="beauty"'],
        "gym": ['"leisure"="fitness_centre"'],
        "real_estate": ['"office"="estate_agent"'],
        "car_repair": ['"shop"="car_repair"'],
    }[category]
    headers = {"User-Agent": "LeadAuditPro/1.0"}
    geo = requests.get("https://nominatim.openstreetmap.org/search",
        params={"q": city, "format": "json", "limit": 1, "countrycodes": "ma"},
        headers=headers, timeout=15).json()
    if not geo:
        return []
    lat, lon = geo[0]["lat"], geo[0]["lon"]
    parts = []
    for tag in tags:
        for key in ("website", "contact:website"):
            parts.append(f'nwr[{tag}]["{key}"](around:15000,{lat},{lon});')
    query = "[out:json][timeout:25];(" + "".join(parts) + ");out tags center 50;"
    data = requests.post("https://overpass-api.de/api/interpreter",
        data={"data": query}, headers=headers, timeout=35).json()
    sites, seen, contacts = [], set(), {}
    for el in data.get("elements", []):
        t = el.get("tags", {})
        site = t.get("website") or t.get("contact:website") or ""
        host = urlparse(site if "://" in site else "https://" + site).netloc.lower()
        host = host[4:] if host.startswith("www.") else host
        chains = ("accor", "hilton", "marriott", "ibis", "novotel", "sofitel",
                  "hyatt", "radisson", "sheraton", "kenzi", "mogador", "booking.com",
                  "facebook.com", "instagram.com", "tiktok.com", "youtube.com", "linktr.ee")
        if site and host and host not in seen and not any(c in host for c in chains):
            seen.add(host)
            sites.append(site)
            contacts[host] = {"name": t.get("name",""),
                "phone": t.get("phone") or t.get("contact:phone",""),
                "email": t.get("email") or t.get("contact:email","")}
        if len(sites) >= limit:
            break
    # DuckDuckGo fallback: real business websites
    try:
        import re as _re
        from urllib.parse import parse_qs as _pq, unquote as _uq
        terms = {"dentist":"dentiste","doctor":"medecin","restaurant":"restaurant",
                 "cafe":"cafe","hotel":"hotel","lawyer":"avocat","salon":"salon coiffure",
                 "gym":"salle de sport","real_estate":"agence immobiliere","car_repair":"garage automobile"}
        city_short = city.split(",")[0].strip()
        base = terms.get(category, category) + " " + city_short + " Maroc"
        hrefs_all = []
        for q in [base, base + " cabinet", base + " centre", base + " contact"]:
            if len(sites) + len(hrefs_all) >= limit + 10:
                break
            r = requests.post("https://html.duckduckgo.com/html/", data={"q": q},
                headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
            hrefs_all += _re.findall(r'class="result__a" href="([^"]+)"', r.text)
        skip = ("facebook","instagram","youtube","google","sahha.ma","dabadoc",
                "mydentistpro","tripadvisor","booking","pagesjaunes","telecontact",
                "annuaire","wikipedia","linkedin","tiktok","duckduckgo","allodentiste","doctolib","vezeeta","med.ma","sante.ma")
        for href in hrefs_all:
            href = href.replace("&amp;","&")
            if "uddg=" in href:
                href = _uq(_pq(urlparse(href).query).get("uddg",[""])[0])
            host = urlparse(href).netloc.lower()
            bare = host[4:] if host.startswith("www.") else host
            if host and bare not in seen and not any(s in host for s in skip) and not bare.endswith((".es",".fr",".be",".ch",".de",".it",".pt",".uk",".us",".ca")):
                seen.add(bare)
                sites.append("https://" + host)
            if len(sites) >= limit:
                break
    except Exception:
        pass
    import json
    with open("osm_contacts.json","w",encoding="utf-8") as f:
        json.dump(contacts,f,ensure_ascii=False)
    return sites

@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    results = []
    if request.method == "POST":
        if request.form.get("action") == "find":
            try:
                sites = find_business_websites(request.form.get("city","").strip(),
                                               request.form.get("category","dentist"))
            except Exception:
                sites = []
        else:
            sites = [s.strip() for s in request.form.get("sites", "").splitlines() if s.strip()][:20]
        def audit_one(site):
            try:
                d = run_audit(site)
                probs = [p["problem"] for p in d["problems"]]
                return {"url": d["final_url"], "score": d["score"], "problems": probs, "phone": d.get("phone",""), "email": d.get("email",""), "social": d.get("social",""), "booking": d.get("booking",False)}
            except Exception as e:
                err = str(e).lower()
                if "certificate" in err or "ssl" in err:
                    msg = "SSL certificate problem"
                elif "timed out" in err or "timeout" in err:
                    msg = "Website is too slow / timeout"
                elif "name resolution" in err or "failed to resolve" in err:
                    msg = "Domain not found"
                else:
                    msg = "Website unreachable or blocked"
                return {"url": site, "score": 0, "problems": [msg]}
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=5) as ex:
            results = list(ex.map(audit_one, sites))
        results.sort(key=lambda x: x["score"])
        try:
            import json
            with open("osm_contacts.json",encoding="utf-8") as f:
                osm = json.load(f)
        except Exception:
            osm = {}
        for r in results:
            host = urlparse(r["url"] if "://" in r["url"] else "https://"+r["url"]).netloc.lower()
            host = host[4:] if host.startswith("www.") else host
            c = osm.get(host,{})
            r["name"] = c.get("name","")
            r["phone"] = r.get("phone") or c.get("phone","")
            r["email"] = r.get("email") or c.get("email","")
        # Find phone via DuckDuckGo when site has none
        for r in results:
            if r.get("phone"):
                continue
            try:
                import re as _re
                from collections import Counter
                host = urlparse(r["url"] if "://" in r["url"] else "https://"+r["url"]).netloc.lower()
                host = host[4:] if host.startswith("www.") else host
                stem = host.split(".")[0].replace("-"," ")
                city_q = (request.form.get("city","") or "").split(",")[0].strip()
                txt = ""
                for q in [host + " telephone", stem + " " + city_q + " telephone"]:
                    resp = requests.post("https://html.duckduckgo.com/html/",
                        data={"q": q},
                        headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
                    txt = _re.sub(r"<[^>]+>", " ", resp.text)
                    if _re.search(r"(?:\+212|0)[\s.-]?[5-7](?:[\s.-]?\d{2}){4}", txt):
                        break
                found = []
                for p in _re.findall(r"(?:\+212|0)[\s.-]?[5-7](?:[\s.-]?\d{2}){4}", txt):
                    d = "".join(ch for ch in p if ch.isdigit())
                    if d.startswith("212"):
                        d = "0" + d[3:]
                    if len(d) == 10 and len(set(d[2:])) > 2:
                        found.append(d)
                if found:
                    mobiles = [d for d in found if d[1] in "67"]
                    pool = mobiles or found
                    r["phone"] = Counter(pool).most_common(1)[0][0]
            except Exception:
                pass
        def domain_key(u):
            host = urlparse(u if "://" in u else "https://" + u).netloc.lower()
            return host[4:] if host.startswith("www.") else host
        saved = {}
        if os.path.exists("leads.csv"):
            with open("leads.csv", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    saved[domain_key(row["website"])] = row
        for r in results:
            saved[domain_key(r["url"])] = {"website": r["url"], "score": r["score"],
                "phone": r.get("phone",""), "email": r.get("email",""),
                "social": r.get("social",""), "booking": r.get("booking",False),
                "problems": "; ".join(r["problems"]), "name": r.get("name",""),
                "city": r.get("city") or request.form.get("city",""), "category": r.get("category") or request.form.get("category","")}
        with open("leads.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems","name","city","category"], extrasaction="ignore")
            w.writeheader()
            for row in sorted(saved.values(), key=lambda x: int(x["score"])):
                w.writerow(row)

    if not results and os.path.exists("leads.csv"):
        try:
            with open("leads.csv", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    results.append({
                        "url": row.get("website", ""),
                        "score": int(float(row.get("score") or 0)),
                        "phone": row.get("phone", ""),
                        "email": row.get("email", ""),
                        "social": row.get("social", ""),
                        "booking": str(row.get("booking")).lower() == "true",
                        "problems": [p.strip() for p in (row.get("problems") or "").split(";") if p.strip()],
                        "name": row.get("name", ""),
                        "city": row.get("city", ""),
                        "category": row.get("category", ""),
                    })
            results.sort(key=lambda x: x["score"])
        except Exception:
            pass
    total = len(results)
    weak = sum(1 for r in results if r["score"] < 80)
    avg = round(sum(r["score"] for r in results) / total) if total else 0

    rows = ""
    for r in results:
        s = r["score"]
        color = "#e11d48" if s < 50 else "#f59e0b" if s < 80 else "#16a34a"
        label = "Needs Work" if s < 50 else "Fair" if s < 80 else "Excellent"
        keys = ["ssl", "unreachable", "phone", "booking", "mobile", "email", "social", "slow"]
        picked = next((p for k in keys for p in r["problems"] if k in p.lower()), r["problems"][0] if r["problems"] else "your website")
        main = picked.lower()
        name = r.get("name") or "votre établissement"
        if "domain not found" in main or "unreachable" in main:
            issue = "votre site web ne fonctionne plus"
        elif "facebook.com" in r["url"] or "instagram.com" in r["url"]:
            issue = "vous n'avez pas encore de site web, seulement une page sur les réseaux sociaux"
        elif "ssl" in main or "certificate" in main:
            issue = "votre site affiche un avertissement de sécurité (problème SSL), ce qui empêche vos clients d'y accéder"
        elif "phone" in main:
            issue = "votre numéro de téléphone n'est pas visible sur votre site"
        elif "booking" in main or "whatsapp" in main:
            issue = "vos clients ne peuvent pas réserver ou commander directement depuis votre site"
        elif "mobile" in main:
            issue = "votre site n'est pas adapté aux téléphones"
        else:
            issue = "quelques points de votre site peuvent être améliorés pour attirer plus de clients"
        city = (r.get("city") or request.form.get("city","") or "votre ville").split(",")[0].strip()
        activity = {"dentist":"des dentistes","doctor":"des cabinets médicaux",
            "restaurant":"des restaurants","cafe":"des cafés","hotel":"des hôtels",
            "lawyer":"des avocats","salon":"des salons","gym":"des salles de sport",
            "real_estate":"des agences immobilières","car_repair":"des garages"
            }.get(r.get("category") or request.form.get("category",""), "des établissements")
        greeting = f"Bonjour {name}," if r.get("name") else "Bonjour,"
        msg = f"{greeting} je suis développeur web. En cherchant {activity} à {city}, j'ai remarqué que {issue}. Je vous ai préparé un petit audit gratuit, je peux vous l'envoyer ?"
        digits = "".join(ch for ch in (r.get("phone") or "") if ch.isdigit())
        if digits.startswith("0") and len(digits) == 10:
            digits = "212" + digits[1:]
        if digits.startswith("0"):
            digits = "212" + digits[1:]
        from urllib.parse import quote
        is_mobile = digits.startswith("2126") or digits.startswith("2127")
        wa_btn = f'<a href="https://wa.me/{digits}?text={quote(msg)}" target="_blank"><button type="button" style="background:#25d366;padding:9px 14px;font-size:14px">💬 WhatsApp</button></a> ' if is_mobile else ""
        sms_btn = f'<a href="sms:+{digits}?body={quote(msg)}"><button type="button" style="background:#7c3aed;padding:9px 14px;font-size:14px">✉️ SMS</button></a>' if is_mobile else ""
        cat = r.get("category") or request.form.get("category", "")
        host = r["url"].split("//")[-1].split("/")[0].replace("www.", "")
        demo_name = r.get("name") or ("" if host.split(".")[0] in ("facebook", "instagram") else host.split(".")[0].replace("-", " ").title())
        site_btn = f'<a href="/demo?name={quote(demo_name)}&phone={quote(r.get("phone") or "")}&city={quote(city)}&category={cat}" target="_blank"><button type="button" style="background:#0891b2;padding:9px 14px;font-size:14px">🌐 Site démo</button></a> ' if cat in ("dentist", "restaurant", "cafe", "salon") and demo_name else ""
        wa = (f'<br>{site_btn}{wa_btn}<a href="tel:+{digits}"><button type="button" style="background:#2563eb;padding:9px 14px;font-size:14px">📞 Call</button></a> {sms_btn}') if len(digits) >= 9 and s < 80 else ""
        contact = f"📞 {r.get('phone') or 'No phone'} · ✉️ {r.get('email') or 'No email'} · {r.get('social') or 'No social'} · {'Booking ✓' if r.get('booking') else 'No booking'}"
        msg_html = f'<div class="msg">{msg}{wa}</div>' if s < 80 else ""
        rows += f"""<div class="row"><div><b>{r.get('name') or r['url']}</b><br><small>{r['url']}</small><br><small>{contact}<br>{', '.join(r['problems']) or 'No major problems'}</small>
        {msg_html}</div>
        <div><b style="color:{color}">{s}/100</b><div class="bar"><div style="width:{s}%;background:{color}"></div></div></div>
        <div>{len(r['problems'])} issues</div>
        <div class="badge" style="background:{color}22;color:{color}">{label}</div></div>"""

    city_val = request.form.get("city","").replace('"',"")
    cat_val = request.form.get("category","dentist")
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>LeadAudit Pro</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;font-family:sans-serif;background:#eef3fa;color:#0f1c33}}
    .app{{display:flex;min-height:100vh}}.side{{width:205px;background:#071a38;color:#fff;padding:22px 14px;flex:none}}
    .logo{{font-size:22px;font-weight:900;margin-bottom:28px}}.logo span{{color:#38bdf8}}
    .nav a{{display:block;text-decoration:none;padding:12px;border-radius:10px;margin:6px 0;color:#cbd5e1}}.nav .active{{background:#075bd6;color:#fff;font-weight:bold}}
    .main{{flex:1;padding:22px;max-width:1050px}}
    .stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0}}
    .stat,.panel{{background:#fff;border-radius:18px;padding:18px;box-shadow:0 4px 18px #0f172a14}}
    .stat b{{font-size:32px;display:block}}.stat small{{color:#64748b}}
    textarea{{width:100%;height:110px;border:1px solid #cbd5e1;border-radius:14px;padding:13px;font-size:16px}}
    button{{background:#075bd6;color:#fff;border:0;border-radius:12px;padding:13px 20px;font-weight:bold;font-size:16px;margin-top:12px}}
    .row{{display:grid;grid-template-columns:1fr 110px 70px 110px;gap:12px;align-items:center;padding:16px 0;border-bottom:1px solid #e2e8f0}}
    .bar{{height:8px;background:#e2e8f0;border-radius:99px}}.bar div{{height:100%;border-radius:99px}}
    .badge{{border-radius:99px;padding:6px 10px;text-align:center;font-size:13px;font-weight:bold}}
    .msg{{background:#eff6ff;border-radius:10px;padding:10px;margin-top:8px;font-size:14px}}
    @media(max-width:700px){{.side{{display:none}}.stats{{grid-template-columns:1fr 1fr}}.row{{grid-template-columns:1fr 85px}}}}
    </style></head><body><div class="app">
    <aside class="side"><div class="logo">LeadAudit <span>Pro</span></div>
    <div class="nav"><a class="active" href="/">▦ Dashboard</a><a href="#find">⌕ Find Businesses</a><a href="#scan">⌂ Audits</a><a href="/leads.pdf">▥ Reports</a><a href="/leads.csv">♟ Leads</a><a href="#add">⚙ Add Lead</a><a href="/builder">🌐 Site Builder</a><a href="/admin">🖼️ Photos</a><a href="/logout">🚪 Logout</a></div></aside>
    <main class="main"><h1>Website Audit Dashboard</h1>
    <p>Scanned {total} businesses · {weak} weak websites found</p>
    <div class="stats">
    <div class="stat"><small>Businesses Scanned</small><b>{total}</b></div>
    <div class="stat"><small>Weak Websites</small><b>{weak}</b></div>
    <div class="stat"><small>Avg. Score</small><b>{avg}/100</b></div>
    <div class="stat"><small>New Leads</small><b>{weak}</b></div></div>
    <div class="panel" id="find" style="margin-bottom:16px"><h2>⌕ Find Businesses</h2>
    <form method="post"><input type="hidden" name="action" value="find">
    <input name="city" required value="{city_val}" placeholder="City, e.g. Casablanca, Morocco" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <select name="category" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px">
    <option value="dentist" {"selected" if cat_val=="dentist" else ""}>Dentists</option><option value="doctor" {"selected" if cat_val=="doctor" else ""}>Doctors / Clinics</option>
    <option value="restaurant" {"selected" if cat_val=="restaurant" else ""}>Restaurants</option><option value="cafe" {"selected" if cat_val=="cafe" else ""}>Cafes</option>
    <option value="hotel" {"selected" if cat_val=="hotel" else ""}>Hotels</option><option value="lawyer" {"selected" if cat_val=="lawyer" else ""}>Lawyers</option>
    <option value="salon" {"selected" if cat_val=="salon" else ""}>Salons</option><option value="gym" {"selected" if cat_val=="gym" else ""}>Gyms</option>
    <option value="real_estate" {"selected" if cat_val=="real_estate" else ""}>Real Estate</option><option value="car_repair" {"selected" if cat_val=="car_repair" else ""}>Car Repair</option></select>
    <button style="background:#0891b2">Find &amp; Scan Businesses</button>
    <button type="button" style="background:#ea4335" onclick="openMaps()">🗺️ Open in Google Maps</button></form>
    <script>
    function openMaps(){{
      var city=document.querySelector('input[name=city]').value.trim();
      var cat=document.querySelector('select[name=category]').value;
      var terms={{dentist:'dentiste',doctor:'medecin',restaurant:'restaurant',cafe:'cafe',hotel:'hotel',lawyer:'avocat',salon:'salon de coiffure',gym:'salle de sport',real_estate:'agence immobiliere',car_repair:'garage automobile'}};
      if(!city){{alert('Enter a city first');return;}}
      var q=encodeURIComponent((terms[cat]||cat)+' '+city);
      window.open('https://www.google.com/maps/search/'+q,'_blank');
    }}
    </script>
    <small>Free OpenStreetMap search · up to 20 websites · may take a minute</small></div>
    <div class="panel" id="scan"><h2>+ New Scan</h2>
    <form method="post"><textarea name="sites" placeholder="example.com&#10;wikipedia.org&#10;joespizza.com"></textarea>
    <button>Start Scan</button> <a href="/leads.csv"><button type="button" style="background:#16a34a">Download Leads CSV</button></a> <a href="/leads.pdf"><button type="button" style="background:#7c3aed">Download PDF Report</button></a></form></div>
    <div class="panel" id="add" style="margin-top:16px"><h2>➕ Add Lead Manually (from Google Maps)</h2>
    <form method="post" action="/add-lead">
    <input name="name" required placeholder="Business name, e.g. Centre dentaire Okhsane" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <input name="phone" required placeholder="Phone, e.g. 0661234567" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <input name="website" placeholder="Website (leave empty if none)" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <button style="background:#16a34a">Save Lead</button></form></div>
    <div class="panel" style="margin-top:16px"><h2>Recent Audits</h2><input id="leadSearch" placeholder="🔎 Search name, phone, city, problem..." style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px"><div id="searchCount"></div>{rows or 'No scans yet.'}</div>
    </main></div>
    <script>document.querySelector('select[name=category]').value="{cat_val}";
    document.querySelectorAll('.msg').forEach(function(box){{
      var text=box.childNodes[0] ? box.childNodes[0].textContent.trim() : '';
      if(!text) return;
      var btn=document.createElement('button'); btn.type='button';
      btn.textContent='📋 Copy';
      btn.style.cssText='background:#0f766e;padding:9px 14px;font-size:14px;margin-left:4px';
      btn.onclick=function(){{
        function done(){{ btn.textContent='✅ Copied'; setTimeout(function(){{btn.textContent='📋 Copy';}},1500); }}
        if(navigator.clipboard && navigator.clipboard.writeText){{
          navigator.clipboard.writeText(text).then(done).catch(function(){{ fallback(); }});
        }} else fallback();
        function fallback(){{
          var ta=document.createElement('textarea'); ta.value=text;
          document.body.appendChild(ta); ta.select();
          try{{ document.execCommand('copy'); done(); }}catch(e){{}}
          ta.remove();
        }}
      }};
      box.appendChild(btn);
    }});
    var searchBox=document.getElementById('leadSearch');
    if(searchBox){{
      searchBox.oninput=function(){{
        var q=searchBox.value.trim().toLowerCase(), shown=0;
        document.querySelectorAll('.row').forEach(function(row){{
          var hit=!q || row.textContent.toLowerCase().indexOf(q)>-1;
          row.style.display=hit?'':'none';
          if(hit) shown++;
        }});
        document.getElementById('searchCount').textContent=q?shown+' result(s)':'';
      }};
    }}
    var firstRow=document.querySelector('.row');
    if(firstRow){{
      var fb=document.createElement('button'); fb.type='button';
      fb.textContent='🎯 Show leads only';
      fb.style.cssText='background:#0f766e;padding:10px 16px;font-size:15px;margin:10px 0';
      var on=false;
      fb.onclick=function(){{ on=!on; fb.textContent=on?'Show all':'🎯 Show leads only';
        document.querySelectorAll('.row').forEach(function(row){{
          var m=row.textContent.match(/(\\d+)\\/100/);
          var score=m?parseInt(m[1]):100;
          var contacted=row.style.opacity==='0.55';
          row.style.display=(on && (score>=80 || contacted))?'none':'';
        }});
      }};
      firstRow.parentNode.insertBefore(fb,firstRow);
    }}
    var counter=document.createElement('div');
    counter.style.cssText='font-weight:bold;margin:8px 0;color:#0f766e';
    if(firstRow) firstRow.parentNode.insertBefore(counter,firstRow);
    function updateCounter(){{
      var today=new Date().toISOString().slice(0,10), totalC=0, todayC=0;
      for(var i=0;i<localStorage.length;i++){{
        var k=localStorage.key(i);
        if(k && k.indexOf('contacted_')===0){{ totalC++; if(localStorage.getItem(k)===today) todayC++; }}
      }}
      counter.textContent='📩 Contacted today: '+todayC+' · Total contacted: '+totalC;
    }}
    document.querySelectorAll('.row').forEach(function(row){{
      var a=row.querySelector('a[href^="tel:"]'); if(!a) return;
      var num=a.href.replace('tel:+','');
      var btn=document.createElement('button'); btn.type='button';
      btn.style.cssText='background:#475569;padding:9px 14px;font-size:14px;margin-left:4px';
      function paint(){{ var done=localStorage.getItem('contacted_'+num);
        btn.textContent=done?'✅ Contacted':'Mark contacted';
        row.style.opacity=done?'0.55':'1'; }}
      btn.onclick=function(){{ if(localStorage.getItem('contacted_'+num)) localStorage.removeItem('contacted_'+num);
        else localStorage.setItem('contacted_'+num,new Date().toISOString().slice(0,10)); paint(); updateCounter(); }};
      a.parentNode.appendChild(btn); paint(); updateCounter();
    }});
    </script>
    </body></html>"""





@app.route("/builder", methods=["GET", "POST"])
def builder():
    if request.method == "POST":
        from urllib.parse import quote_plus
        q = "&".join(k + "=" + quote_plus(request.form.get(k, "").strip())
                     for k in ("name", "phone", "city", "category"))
        if request.form.get("action") == "download":
            q += "&download=1"
        return redirect("/demo?" + q)
    return """<!doctype html><html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>Website Builder</title><style>
    body{font-family:Arial,sans-serif;background:#f0fdfa;margin:0;padding:24px}
    form{max-width:420px;margin:auto;background:#fff;padding:24px;border-radius:18px;box-shadow:0 4px 18px #0001}
    label{font-weight:700;display:block;margin:14px 0 6px}
    input,select{width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:10px;box-sizing:border-box;font-size:16px}
    button{width:100%;margin-top:20px;padding:15px;border:0;border-radius:99px;background:#0891b2;color:#fff;font-weight:800;font-size:16px}
    </style></head><body><form method="post"><h2>🦷 Générer un site</h2>
    <label>Nom du cabinet</label><input name="name" required placeholder="Agadir Dental">
    <label>Téléphone / WhatsApp</label><input name="phone" required placeholder="0659511665">
    <label>Ville</label><input name="city" required placeholder="Agadir">
    <label>Catégorie</label><select name="category">
    <option value="dentist">🦷 Dentiste</option>
    <option value="restaurant">🍽️ Restaurant</option>
    <option value="cafe">☕ Café</option>
    <option value="salon">💇 Salon de coiffure</option></select>
    <button name="action" value="preview">Générer le site</button>
    <button name="action" value="download" style="background:#0f172a">⬇️ Télécharger index.html</button></form></body></html>"""

@app.route("/demo")
def demo():
    name = request.args.get("name","Centre Dentaire").strip() or "Centre Dentaire"
    phone = request.args.get("phone","").strip()
    city = request.args.get("city","Agadir").strip() or "Agadir"
    digits = "".join(c for c in phone if c.isdigit())
    if digits.startswith("0"):
        digits = "212" + digits[1:]
    wa = "https://wa.me/" + digits if digits else "#"
    category = request.args.get("category", "dentist")
    TEMPLATES = {
        "dentist": {"emoji": "🦷", "color": "#0891b2", "cta": "Prendre rendez-vous",
            "headline": "Votre sourire, notre priorité à {city}",
            "intro": "{name} vous accueille dans un cadre moderne et confortable, avec des soins dentaires de qualité pour toute la famille.",
            "services": [
                ("Implantologie", "Remplacez une dent manquante par un implant fixe, naturel et durable."),
                ("Blanchiment dentaire", "Retrouvez un sourire éclatant en une seule séance, en toute sécurité."),
                ("Orthodontie", "Alignez vos dents avec des bagues discrètes ou des gouttières transparentes."),
                ("Facettes en céramique", "Corrigez la forme et la couleur de vos dents pour un sourire parfait."),
                ("Prothèses", "Couronnes et bridges sur mesure, confortables et esthétiques."),
                ("Urgences dentaires", "Douleur ou dent cassée ? Nous vous recevons le jour même.")]},
        "restaurant": {"emoji": "🍽️", "color": "#ea580c", "cta": "Réserver une table",
            "headline": "Une cuisine savoureuse au cœur de {city}",
            "intro": "{name} vous propose des plats frais et généreux, préparés chaque jour avec des produits du marché.",
            "services": [
                ("Menu du jour", "Un plat frais et complet, différent chaque jour, au meilleur prix."),
                ("Grillades", "Viandes grillées au feu de bois, marinées aux épices marocaines."),
                ("Plats traditionnels", "Tajines, couscous et pastilla préparés comme à la maison."),
                ("Livraison", "Commandez par WhatsApp, nous livrons rapidement à {city}.")]},
        "cafe": {"emoji": "☕", "color": "#92400e", "cta": "Nous contacter",
            "headline": "Votre pause café préférée à {city}",
            "intro": "{name} vous accueille chaque jour pour un café de qualité, des jus frais et des pâtisseries maison.",
            "services": [
                ("Cafés", "Espresso, cappuccino et café crème préparés par nos baristas."),
                ("Jus frais", "Orange, avocat et cocktails de fruits pressés à la commande."),
                ("Petit-déjeuner", "Formules complètes servies toute la matinée."),
                ("Pâtisseries", "Croissants, msemen et gâteaux maison chaque matin.")]},
        "salon": {"emoji": "💇", "color": "#db2777", "cta": "Prendre rendez-vous",
            "headline": "Révélez votre beauté à {city}",
            "intro": "{name} prend soin de vos cheveux et de votre beauté avec des produits professionnels.",
            "services": [
                ("Coupe & brushing", "Une coupe moderne adaptée à votre visage."),
                ("Coloration", "Balayage, mèches et couleurs tendance sans abîmer vos cheveux."),
                ("Lissage", "Lissage brésilien et soins kératine pour des cheveux soyeux."),
                ("Manucure", "Pose de vernis semi-permanent et soins des mains.")]},
    }
    tpl = TEMPLATES.get(category, TEMPLATES["dentist"])
    color = tpl["color"]
    headline = tpl["headline"].replace("{city}", city)
    intro = tpl["intro"].replace("{name}", name).replace("{city}", city)
    services = [(t, d.replace("{city}", city)) for t, d in tpl["services"]]
    cards = "".join(f"<div class='card'><h3>{t}</h3><p>{d}</p></div>" for t, d in services)
    os.makedirs("static/uploads", exist_ok=True)
    photos = sorted(f for f in os.listdir("static/uploads") if f.lower().endswith((".jpg",".jpeg",".png",".webp")))
    gallery = ("<section><h2>Nos photos</h2><div class='grid'>" + "".join(
        f"<img src='/static/uploads/{p}' style='width:100%;height:220px;object-fit:cover;border-radius:18px'>" for p in photos)
        + "</div></section>") if photos else ""
    html = f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{name} - {city}</title>
    <style>
    body{{margin:0;font-family:Arial,sans-serif;color:#0f172a;background:#f8fafc}}
    header{{background:#fff;padding:16px 5%;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;box-shadow:0 2px 10px #0001}}
    .logo{{font-size:22px;font-weight:800;color:{color}}}
    .btn{{background:{color};color:#fff;padding:12px 20px;border-radius:99px;text-decoration:none;font-weight:700;display:inline-block}}
    .wa{{background:#25d366}}
    .hero{{padding:70px 5%;text-align:center;background:linear-gradient(135deg,#ecfeff,#f0fdf4)}}
    .hero h1{{font-size:42px;margin:0 0 14px}}
    .hero p{{font-size:19px;color:#475569;max-width:650px;margin:0 auto 26px}}
    .stars{{color:#f59e0b;font-size:22px}}
    section{{padding:50px 5%;max-width:1100px;margin:auto}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}}
    .card{{background:#fff;padding:24px;border-radius:18px;box-shadow:0 4px 18px #0001}}
    .card h3{{color:{color};margin-top:0}}
    footer{{background:#0f172a;color:#fff;text-align:center;padding:34px 5%}}
    @media(max-width:640px){{.hero h1{{font-size:30px}}.logo{{font-size:17px}}header .btn{{padding:9px 13px;font-size:14px}}}}
    .float{{position:fixed;right:18px;bottom:18px;background:#25d366;color:#fff;padding:15px 20px;border-radius:99px;text-decoration:none;font-weight:800;box-shadow:0 8px 24px #0003}}
    </style></head><body>
    <header><div class="logo">{tpl['emoji']} {name}</div><a class="btn" href="{wa}">{tpl['cta']}</a></header>
    <div class="hero"><div class="stars">★★★★★</div>
    <h1>{headline}</h1>
    <p>{intro}</p>
    <a class="btn wa" href="{wa}">💬 WhatsApp</a>
    <a class="btn" href="tel:{phone}">📞 {phone}</a></div>
    <section><h2>Nos services</h2><div class="grid">{cards}</div></section>
    {gallery}<section><h2>Pourquoi nous choisir ?</h2><div class="grid">
    <div class="card"><h3>⭐ Avis Google</h3><p>Des centaines de clients satisfaits nous font confiance.</p></div>
    <div class="card"><h3>🕐 Horaires</h3><p>Lundi - Vendredi : 9h-13h / 15h-19h<br>Samedi : 9h-13h</p></div>
    <div class="card"><h3>📍 {city}</h3><p>Un établissement facile d'accès, au cœur de {city}.</p></div>
    </div></section>
    <footer><h2>{name}</h2><p>{city} · {phone}</p><p><small>Maquette de démonstration</small></p></footer>
    <a class="float" href="{wa}">💬 WhatsApp</a>
    </body></html>"""
    if request.args.get("download"):
        return send_file(io.BytesIO(html.encode("utf-8")), as_attachment=True,
                         download_name="index.html", mimetype="text/html")
    return html


@app.route("/admin", methods=["GET", "POST"])
def admin():
    os.makedirs("static/uploads", exist_ok=True)
    if request.method == "POST":
        f = request.files.get("photo")
        slug = re.sub(r"[^a-z0-9]+", "-", request.form.get("business", "").lower()).strip("-")
        if f and slug and f.filename.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            os.makedirs("static/uploads/" + slug, exist_ok=True)
            f.save("static/uploads/%s/%d.%s" % (slug, int(time.time()), f.filename.rsplit(".", 1)[-1].lower()))
        return redirect("/admin")
    items = ""
    for slug in sorted(os.listdir("static/uploads")):
        sub = os.path.join("static/uploads", slug)
        if not os.path.isdir(sub):
            continue
        for p in sorted(os.listdir(sub)):
            items += ("<div><b>" + slug + "</b><img src='/static/uploads/" + slug + "/" + p + "' style='width:100%;height:150px;object-fit:cover;border-radius:12px'>"
                      "<form method='post' action='/admin/delete/" + slug + "/" + p + "'><button style='background:#e11d48'>Supprimer</button></form></div>")
    return ("<!doctype html><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>"
            "<style>body{font-family:sans-serif;background:#eef3fa;padding:20px}"
            ".grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:14px}"
            "button{width:100%;padding:12px;margin-top:8px;background:#075bd6;color:#fff;border:0;border-radius:10px;font-weight:bold}</style>"
            "<h2>Photos du site</h2><p><a href='/dashboard'>Dashboard</a> · <a href='/logout'>Logout</a></p>"
            "<form method='post' enctype='multipart/form-data'><input name='business' placeholder='Nom du client (ex: Agadirdental)' required style='width:100%;padding:12px;margin-bottom:10px;border:1px solid #cbd5e1;border-radius:10px;box-sizing:border-box'><input type='file' name='photo' accept='image/*' required>"
            "<button>Ajouter la photo</button></form><div class='grid' style='margin-top:20px'>"
            + (items or "<p>Aucune photo.</p>") + "</div>")

@app.route("/admin/delete/<slug>/<name>", methods=["POST"])
def admin_delete(slug, name):
    path = os.path.join("static/uploads", os.path.basename(slug), os.path.basename(name))
    if os.path.exists(path):
        os.remove(path)
    return redirect("/admin")

@app.route("/add-lead", methods=["POST"])
def add_lead():
    name = request.form.get("name","").strip()
    phone = request.form.get("phone","").strip()
    website = request.form.get("website","").strip()
    rows = []
    if os.path.exists("leads.csv"):
        with open("leads.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    key = (website or name).lower()
    rows = [r for r in rows if (r.get("website") or r.get("name") or "").lower() != key]
    rows.append({"website": website or name, "score": 0, "phone": phone,
                 "email": "", "social": "", "booking": False,
                 "problems": "No website" if not website else "Added manually",
                 "name": name})
    with open("leads.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems","name"], extrasaction="ignore")
        w.writeheader()
        for row in sorted(rows, key=lambda x: int(x["score"])):
            w.writerow(row)
    return redirect("/dashboard")

@app.route("/leads.csv")
def download_leads():
    if not os.path.exists("leads.csv"):
        return "No leads yet. Run a scan first.", 404
    return send_file("leads.csv", as_attachment=True, download_name="leads.csv")


@app.route("/leads.pdf")
def download_pdf():
    if not os.path.exists("leads.csv"):
        return "No leads yet. Run a scan first.", 404
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors

    with open("leads.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["score"]))

    styles = getSampleStyleSheet()
    story = [Paragraph("LeadAudit Pro - Website Audit Report", styles["Title"]),
             Paragraph(f"{len(rows)} websites checked · Weakest first", styles["Normal"]),
             Spacer(1, 6*mm)]
    data = [["Website", "Score", "Phone", "Email", "Main problems"]]
    for r in rows:
        data.append([
            Paragraph(r["website"], styles["Normal"]),
            r["score"] + "/100",
            Paragraph(r["phone"] or "-", styles["Normal"]),
            Paragraph(r["email"] or "-", styles["Normal"]),
            Paragraph(r["problems"] or "No major problems", styles["Normal"]),
        ])
    table = Table(data, colWidths=[38*mm, 16*mm, 28*mm, 32*mm, 66*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#071a38")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(table)
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=12*mm, rightMargin=12*mm).build(story)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name="leads-report.pdf", mimetype="application/pdf")

# ============================================================
# Run application
# ============================================================

if __name__ == "__main__":

    app.run(
        host="0.0.0.0",
        port=5000,
        debug=True
    )
