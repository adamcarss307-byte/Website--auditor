text=open("app.py",encoding="utf-8").read()
old='        main = r["problems"][0].lower() if r["problems"] else "your website"'
new='''        keys = ["phone", "booking", "mobile", "email", "social", "ssl", "unreachable", "slow"]
        picked = next((p for k in keys for p in r["problems"] if k in p.lower()), r["problems"][0] if r["problems"] else "your website")
        main = picked.lower()'''
assert old in text
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Outreach fixed OK")
