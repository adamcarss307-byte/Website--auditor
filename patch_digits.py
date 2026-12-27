text=open("app.py",encoding="utf-8").read()
old='''        digits = "".join(ch for ch in (r.get("phone") or "") if ch.isdigit())'''
new='''        digits = "".join(ch for ch in (r.get("phone") or "") if ch.isdigit())
        if digits.startswith("0") and len(digits) == 10:
            digits = "212" + digits[1:]'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Digits OK")
