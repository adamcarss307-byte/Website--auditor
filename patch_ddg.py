text=open("app.py",encoding="utf-8").read()
old='''    import json
    with open("osm_contacts.json","w",encoding="utf-8") as f:'''
new='''    # DuckDuckGo fallback: real business websites
    try:
        import re as _re
        from urllib.parse import parse_qs as _pq, unquote as _uq
        terms = {"dentist":"dentiste","doctor":"medecin","restaurant":"restaurant",
                 "cafe":"cafe","hotel":"hotel","lawyer":"avocat","salon":"salon coiffure",
                 "gym":"salle de sport","real_estate":"agence immobiliere","car_repair":"garage automobile"}
        city_short = city.split(",")[0].strip()
        q = terms.get(category, category) + " " + city_short
        r = requests.post("https://html.duckduckgo.com/html/", data={"q": q},
            headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
        skip = ("facebook","instagram","youtube","google","sahha.ma","dabadoc",
                "mydentistpro","tripadvisor","booking","pagesjaunes","telecontact",
                "annuaire","wikipedia","linkedin","tiktok","duckduckgo")
        for href in _re.findall(r'class="result__a" href="([^"]+)"', r.text):
            href = href.replace("&amp;","&")
            if "uddg=" in href:
                href = _uq(_pq(urlparse(href).query).get("uddg",[""])[0])
            host = urlparse(href).netloc.lower()
            bare = host[4:] if host.startswith("www.") else host
            if host and bare not in seen and not any(s in host for s in skip):
                seen.add(bare)
                sites.append("https://" + host)
            if len(sites) >= limit:
                break
    except Exception:
        pass
    import json
    with open("osm_contacts.json","w",encoding="utf-8") as f:'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("DDG OK")
