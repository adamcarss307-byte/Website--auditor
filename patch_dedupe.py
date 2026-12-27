text=open("app.py",encoding="utf-8").read()
old='''        new_file = not os.path.exists("leads.csv")
        with open("leads.csv", "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new_file:
                w.writerow(["website","score","phone","email","social","booking","problems"])
            for r in results:
                w.writerow([r["url"], r["score"], r.get("phone",""), r.get("email",""),
                            r.get("social",""), r.get("booking",False), "; ".join(r["problems"])])'''
new='''        saved = {}
        if os.path.exists("leads.csv"):
            with open("leads.csv", encoding="utf-8") as f:
                for row in csv.DictReader(f):
                    saved[row["website"]] = row
        for r in results:
            saved[r["url"]] = {"website": r["url"], "score": r["score"],
                "phone": r.get("phone",""), "email": r.get("email",""),
                "social": r.get("social",""), "booking": r.get("booking",False),
                "problems": "; ".join(r["problems"])}
        with open("leads.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=["website","score","phone","email","social","booking","problems"])
            w.writeheader()
            for row in sorted(saved.values(), key=lambda x: int(x["score"])):
                w.writerow(row)'''
assert old in text
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Dedupe added OK")
