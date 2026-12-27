text=open("app.py",encoding="utf-8").read()
old='''    phones = sorted(set(candidates))'''
new='''    def _valid_phone(p):
        d = re.sub(r"\\D", "", p)
        return len(d) >= 9 and len(set(d[-8:])) > 2
    phones = sorted({c for c in candidates if _valid_phone(c)},
        key=lambda p: 0 if re.sub(r"\\D","",p).lstrip("212").startswith(("6","7")) or re.sub(r"\\D","",p).startswith(("06","07")) else 1)'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Fake2 OK")
