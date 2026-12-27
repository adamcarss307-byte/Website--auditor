import os
import httpx
from bs4 import BeautifulSoup
from report_pdf import generate_pdf

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    print("ERROR: GEMINI_API_KEY is not set.")
    exit()

GEMINI_URL = "https://generativelanguage.googleapis.com/v1/interactions"
MODEL = "gemini-3.6-flash"

url = input("Enter website URL: ").strip()

if not url.startswith(("http://", "https://")):
    url = "https://" + url

try:
    response = httpx.get(
        url,
        timeout=15,
        follow_redirects=True,
        headers={"User-Agent": "WebsiteAuditor/1.0"}
    )

    soup = BeautifulSoup(response.text, "html.parser")
    final_url = str(response.url)

    title = soup.title.string.strip() if soup.title and soup.title.string else ""

    description = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    meta_description_ok = bool(
        description and description.get("content", "").strip()
    )

    h1_tags = soup.find_all("h1")
    h2_tags = soup.find_all("h2")

    images = soup.find_all("img")

    missing_alt = [
        img for img in images
        if not img.get("alt", "").strip()
    ]

    canonical = soup.find(
        "link",
        attrs={"rel": "canonical"}
    )

    links = soup.find_all("a", href=True)

    https_ok = final_url.startswith("https://")
    title_ok = bool(title)
    h1_ok = bool(h1_tags)
    alt_ok = len(missing_alt) == 0
    canonical_ok = bool(
        canonical and canonical.get("href")
    )

    checks = [
        title_ok,
        meta_description_ok,
        h1_ok,
        alt_ok,
        canonical_ok,
        https_ok
    ]

    score = int(
        (sum(checks) / len(checks)) * 100
    )

    audit_data = {
        "status_code": response.status_code,
        "final_url": final_url,
        "title_exists": title_ok,
        "title": title,
        "meta_description_exists": meta_description_ok,
        "h1_count": len(h1_tags),
        "h2_count": len(h2_tags),
        "image_count": len(images),
        "images_missing_alt": len(missing_alt),
        "canonical_exists": canonical_ok,
        "https": https_ok,
        "links_found": len(links),
        "page_size_bytes": len(response.content),
        "score": score
    }

    print("\nWebsite Audit")
    print("=" * 50)

    print("Status:", response.status_code)
    print("Final URL:", final_url)
    print("Title:", title if title else "MISSING")
    print("Meta description:", "OK" if meta_description_ok else "MISSING")
    print("H1 count:", len(h1_tags))
    print("H2 count:", len(h2_tags))
    print("Images:", len(images))
    print("Images missing ALT:", len(missing_alt))
    print("Canonical:", "OK" if canonical_ok else "MISSING")
    print("HTTPS:", "OK" if https_ok else "NOT SECURE")
    print("Links found:", len(links))
    print("Page size:", len(response.content), "bytes")

    print("\nTechnical Score")
    print("=" * 50)
    print(f"Score: {score}/100")

    prompt = f"""
You are a professional website SEO and technical auditor.

You MUST follow these rules:

- Use ONLY the information provided in the audit data.
- NEVER invent a date.
- NEVER invent traffic numbers.
- NEVER invent rankings.
- NEVER claim that Google definitely penalizes the website.
- NEVER invent technologies or problems that were not detected.
- Do not change the local score.
- Clearly separate detected problems from recommendations.
- If the data is insufficient to prove something, say that it requires further checking.

Audit data:

{audit_data}

Create a professional report with exactly these sections:

1. Overall Assessment
2. Detected Problems
3. Good Points
4. Recommended Fixes
5. Priority

The local score is:
{score}/100

Use simple professional language.
Do not create a fake audit date.
"""

    data = {
        "model": MODEL,
        "input": prompt,
        "store": False
    }

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": API_KEY
    }

    print("\nAI Analysis")
    print("=" * 50)

    ai_response = httpx.post(
        GEMINI_URL,
        headers=headers,
        json=data,
        timeout=120
    )

    if ai_response.status_code != 200:
        print("Gemini API Error:")
        print(ai_response.text)
        exit()

    result = ai_response.json()

    answer = ""

    for step in result.get("steps", []):
        if step.get("type") == "model_output":
            for item in step.get("content", []):
                if item.get("type") == "text":
                    answer += item.get("text", "")

    print(answer)

    domain = final_url.replace("https://", "").replace("http://", "")
    domain = domain.split("/")[0]
    domain = domain.replace(":", "_")

    os.makedirs("reports", exist_ok=True)

    pdf_file = f"reports/audit_{domain}.pdf"

    generate_pdf(
        audit_data,
        answer,
        pdf_file
    )

    print("\nPDF Report")
    print("=" * 50)
    print("PDF created:", pdf_file)

except Exception as error:
    print("ERROR:", error)
