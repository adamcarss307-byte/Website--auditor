text=open("app.py",encoding="utf-8").read()
old='''        msg = f"Bonjour {name}, je suis développeur web.'''
new='''        greeting = f"Bonjour {name}," if r.get("name") else "Bonjour,"
        msg = f"{greeting} je suis développeur web.'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Msg OK")
