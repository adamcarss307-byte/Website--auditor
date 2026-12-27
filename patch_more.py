text=open("app.py",encoding="utf-8").read()
text=text.replace("def find_business_websites(city, category, limit=10):",
                  "def find_business_websites(city, category, limit=20):",1)
text=text.replace('"annuaire","wikipedia","linkedin","tiktok","duckduckgo")',
                  '"annuaire","wikipedia","linkedin","tiktok","duckduckgo","allodentiste","doctolib","vezeeta","med.ma","sante.ma")',1)
old='''        q = terms.get(category, category) + " " + city_short
        r = requests.post("https://html.duckduckgo.com/html/", data={"q": q},
            headers={"User-Agent":"Mozilla/5.0"}, timeout=20)'''
new='''        base = terms.get(category, category) + " " + city_short
        hrefs_all = []
        for q in [base, base + " cabinet", base + " centre", base + " contact"]:
            if len(sites) + len(hrefs_all) >= limit + 10:
                break
            r = requests.post("https://html.duckduckgo.com/html/", data={"q": q},
                headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
            hrefs_all += _re.findall(r'class="result__a" href="([^"]+)"', r.text)'''
assert old in text
text=text.replace(old,new,1)
text=text.replace('''        for href in _re.findall(r'class="result__a" href="([^"]+)"', r.text):''',
                  '''        for href in hrefs_all:''',1)
open("app.py","w",encoding="utf-8").write(text)
print("More OK")
