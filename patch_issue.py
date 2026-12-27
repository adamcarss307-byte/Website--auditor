text=open("app.py",encoding="utf-8").read()
text=text.replace(
'keys = ["phone", "booking", "mobile", "email", "social", "ssl", "unreachable", "slow"]',
'keys = ["ssl", "unreachable", "phone", "booking", "mobile", "email", "social", "slow"]',1)
old='''        elif "phone" in main:'''
new='''        elif "ssl" in main or "certificate" in main:
            issue = "votre site affiche un avertissement de sécurité (problème SSL), ce qui empêche vos clients d'y accéder"
        elif "phone" in main:'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Issue OK")
