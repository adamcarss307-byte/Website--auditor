text=open("app.py",encoding="utf-8").read()

text=text.replace(
 'w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems"])',
 'w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems","name"], extrasaction="ignore")',1)

text=text.replace(
 '"problems": "; ".join(r["problems"])}',
 '"problems": "; ".join(r["problems"]), "name": r.get("name","")}',1)

old='''    <div class="panel" style="margin-top:16px"><h2>Recent Audits</h2>'''
new='''    <div class="panel" style="margin-top:16px"><h2>➕ Add Lead Manually (from Google Maps)</h2>
    <form method="post" action="/add-lead">
    <input name="name" required placeholder="Business name, e.g. Centre dentaire Okhsane" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <input name="phone" required placeholder="Phone, e.g. 0661234567" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <input name="website" placeholder="Website (leave empty if none)" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <button style="background:#16a34a">Save Lead</button></form></div>
    <div class="panel" style="margin-top:16px"><h2>Recent Audits</h2>'''
assert old in text
text=text.replace(old,new,1)

route='''
@app.route("/add-lead", methods=["POST"])
def add_lead():
    name = request.form.get("name","").strip()
    phone = request.form.get("phone","").strip()
    website = request.form.get("website","").strip()
    rows = []
    if os.path.exists("leads.csv"):
        with open("leads.csv", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    key = (website or name).lower()
    rows = [r for r in rows if (r.get("website") or r.get("name") or "").lower() != key]
    rows.append({"website": website or name, "score": 0, "phone": phone,
                 "email": "", "social": "", "booking": False,
                 "problems": "No website" if not website else "Added manually",
                 "name": name})
    with open("leads.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems","name"], extrasaction="ignore")
        w.writeheader()
        for row in sorted(rows, key=lambda x: int(x["score"])):
            w.writerow(row)
    return redirect("/dashboard")

'''
anchor='@app.route("/leads.csv")'
assert anchor in text
text=text.replace(anchor, route + anchor, 1)

open("app.py","w",encoding="utf-8").write(text)
print("Manual OK")
