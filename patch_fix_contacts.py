text=open("app.py",encoding="utf-8").read()
old='''    emails = sorted(set(re.findall(r"[a-z0-9._%+-]+@[a-z0-9.-]+\\.[a-z]{2,}", lower)))
    phones = sorted(set(re.findall(r"\\+?\\d[\\d\\s\\-\\(\\)]{7,}\\d", html)))'''
new='''    emails = [e for e in sorted(set(re.findall(r"[a-z0-9._%+-]+@[a-z0-9.-]+\\.[a-z]{2,}", lower)))
              if not e.endswith((".png",".jpg",".jpeg",".gif",".svg",".webp",".css",".js"))]
    tel_links = re.findall(r'href=["\\']tel:([^"\\']+)', lower)
    wa_links = re.findall(r'wa\\.me/(\\d{8,15})', lower)
    candidates = tel_links + ["+"+w for w in wa_links]
    for p in re.findall(r"\\+\\d[\\d\\s\\-\\(\\)]{7,}\\d|\\(\\d{3}\\)\\s*\\d{3}[\\s\\-]\\d{4}", html):
        digits = re.sub(r"\\D", "", p)
        if 9 <= len(digits) <= 15:
            candidates.append(p.strip())
    phones = sorted(set(candidates))'''
assert old in text, "Old contact code not found"
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Contact extraction fixed OK")
