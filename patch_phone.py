text=open("app.py",encoding="utf-8").read()
old='''        def domain_key(u):'''
new='''        # Find phone via DuckDuckGo when site has none
        for r in results:
            if r.get("phone"):
                continue
            try:
                import re as _re
                from collections import Counter
                host = urlparse(r["url"] if "://" in r["url"] else "https://"+r["url"]).netloc.lower()
                host = host[4:] if host.startswith("www.") else host
                resp = requests.post("https://html.duckduckgo.com/html/",
                    data={"q": host + " telephone"},
                    headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
                txt = _re.sub(r"<[^>]+>", " ", resp.text)
                found = []
                for p in _re.findall(r"(?:\\+212|0)[\\s.-]?[5-7](?:[\\s.-]?\\d{2}){4}", txt):
                    d = "".join(ch for ch in p if ch.isdigit())
                    if d.startswith("212"):
                        d = "0" + d[3:]
                    if len(d) == 10:
                        found.append(d)
                if found:
                    mobiles = [d for d in found if d[1] in "67"]
                    pool = mobiles or found
                    r["phone"] = Counter(pool).most_common(1)[0][0]
            except Exception:
                pass
        def domain_key(u):'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Phone finder OK")
