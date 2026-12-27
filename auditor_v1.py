import httpx
from bs4 import BeautifulSoup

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

    print("\nWebsite Audit")
    print("=" * 50)

    print("Status:", response.status_code)
    print("Final URL:", final_url)

    title = soup.title.string.strip() if soup.title and soup.title.string else None

    if title:
        print("Title: OK")
        print("Title text:", title)
    else:
        print("Title: MISSING")

    description = soup.find("meta", attrs={"name": "description"})

    if description and description.get("content", "").strip():
        print("Meta description: OK")
    else:
        print("Meta description: MISSING")

    h1_tags = soup.find_all("h1")
    print("H1:", "OK" if h1_tags else "MISSING")
    print("H1 count:", len(h1_tags))

    h2_tags = soup.find_all("h2")
    print("H2 count:", len(h2_tags))

    images = soup.find_all("img")
    missing_alt = [
        img for img in images
        if not img.get("alt", "").strip()
    ]

    print("Images:", len(images))
    print("Images missing ALT:", len(missing_alt))

    canonical = soup.find("link", attrs={"rel": "canonical"})

    if canonical and canonical.get("href"):
        print("Canonical: OK")
    else:
        print("Canonical: MISSING")

    if final_url.startswith("https://"):
        print("HTTPS: OK")
    else:
        print("HTTPS: NOT SECURE")

    links = soup.find_all("a", href=True)
    print("Links found:", len(links))

    print("Page size:", len(response.content), "bytes")

    checks = [
        bool(title),
        bool(description and description.get("content", "").strip()),
        bool(h1_tags),
        len(missing_alt) == 0,
        bool(canonical and canonical.get("href")),
        final_url.startswith("https://")
    ]

    score = int((sum(checks) / len(checks)) * 100)

    print("\nSEO / Technical Score")
    print("=" * 50)
    print(f"Score: {score}/100")

except Exception as error:
    print("ERROR:", error)
