s = open("app.py", encoding="utf-8").read()

s = s.replace(
 '"problems": "; ".join(r["problems"]), "name": r.get("name","")}',
 '"problems": "; ".join(r["problems"]), "name": r.get("name",""),\n                "city": r.get("city") or request.form.get("city",""), "category": r.get("category") or request.form.get("category","")}', 1)

s = s.replace(
 'fieldnames=["website","score","phone","email","social","booking","problems","name"]',
 'fieldnames=["website","score","phone","email","social","booking","problems","name","city","category"]', 1)

s = s.replace(
 '                        "name": row.get("name", ""),',
 '                        "name": row.get("name", ""),\n                        "city": row.get("city", ""),\n                        "category": row.get("category", ""),', 1)

s = s.replace(
 'city = (request.form.get("city","") or "votre ville")',
 'city = (r.get("city") or request.form.get("city","") or "votre ville")', 1)

s = s.replace(
 '}.get(request.form.get("category",""), "des établissements")',
 '}.get(r.get("category") or request.form.get("category",""), "des établissements")', 1)

open("app.py", "w", encoding="utf-8").write(s)
print("patched")
