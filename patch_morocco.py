s = open("app.py", encoding="utf-8").read()

s = s.replace('params={"q": city, "format": "json", "limit": 1},',
              'params={"q": city, "format": "json", "limit": 1, "countrycodes": "ma"},', 1)
s = s.replace("(around:50000,", "(around:15000,", 1)
s = s.replace('base = terms.get(category, category) + " " + city_short',
              'base = terms.get(category, category) + " " + city_short + " Maroc"', 1)
s = s.replace('if host and bare not in seen and not any(s in host for s in skip):',
              'if host and bare not in seen and not any(s in host for s in skip) and not bare.endswith((".es",".fr",".be",".ch",".de",".it",".pt",".uk",".us",".ca")):', 1)

open("app.py", "w", encoding="utf-8").write(s)
print("patched")
