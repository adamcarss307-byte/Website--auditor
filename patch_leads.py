text=open("app.py",encoding="utf-8").read()
if "import csv" not in text:
    text=text.replace("import io","import io\nimport csv\nimport os",1)

old="        results.sort(key=lambda x: x[\"score\"])"
new=old+'''
        new_file = not os.path.exists("leads.csv")
        with open("leads.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(["website","score","phone","email","social","booking","problems"])
            for r in results:
                w.writerow([r["url"], r["score"], r.get("phone",""), r.get("email",""),
                            r.get("social",""), r.get("booking",False), "; ".join(r["problems"])])'''
assert old in text and "leads.csv" not in text
text=text.replace(old,new,1)

old2="<button>Start Scan</button></form></div>"
new2='<button>Start Scan</button> <a href="/leads.csv"><button type="button" style="background:#16a34a">Download Leads CSV</button></a></form></div>'
assert old2 in text
text=text.replace(old2,new2,1)

route='''
@app.route("/leads.csv")
def download_leads():
    if not os.path.exists("leads.csv"):
        return "No leads yet. Run a scan first.", 404
    return send_file("leads.csv", as_attachment=True, download_name="leads.csv")

'''
marker="# ============================================================\n# Run application"
assert marker in text
text=text.replace(marker, route+marker,1)
open("app.py","w",encoding="utf-8").write(text)
print("Leads CSV added OK")
