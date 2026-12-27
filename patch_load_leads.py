s = open("app.py", encoding="utf-8").read()
anchor = "    total = len(results)"
code = '''    if not results and os.path.exists("leads.csv"):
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
                    })
            results.sort(key=lambda x: x["score"])
        except Exception:
            pass
'''
assert anchor in s and "patch_load_leads" not in s
if 'if not results and os.path.exists("leads.csv")' not in s:
    s = s.replace(anchor, code + anchor, 1)
    open("app.py", "w", encoding="utf-8").write(s)
    print("patched")
else:
    print("already patched")
