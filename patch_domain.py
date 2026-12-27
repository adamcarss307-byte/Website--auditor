text=open("app.py",encoding="utf-8").read()
old='''        saved = {}
        if os.path.exists("leads.csv"):
            with open("leads.csv", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    saved[row["website"]] = row
        for r in results:
            saved[r["url"]] = {'''
new='''        def domain_key(u):
            host = urlparse(u if "://" in u else "https://" + u).netloc.lower()
            return host[4:] if host.startswith("www.") else host
        saved = {}
        if os.path.exists("leads.csv"):
            with open("leads.csv", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    saved[domain_key(row["website"])] = row
        for r in results:
            saved[domain_key(r["url"])] = {'''
assert old in text, "Run patch_dedupe.py first"
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Domain dedupe OK")
