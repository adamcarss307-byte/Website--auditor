text=open("app.py",encoding="utf-8").read()

old='''        msg = f"Hi, I checked {r['url']} and noticed: {main}. This may be costing you customers. I made a short audit report, want me to send it?"'''
new='''        name = r.get("name") or "votre établissement"
        if "domain not found" in main or "unreachable" in main:
            issue = "votre site web ne fonctionne plus"
        elif "facebook.com" in r["url"] or "instagram.com" in r["url"]:
            issue = "vous n'avez pas encore de site web, seulement une page sur les réseaux sociaux"
        elif "phone" in main:
            issue = "votre numéro de téléphone n'est pas visible sur votre site"
        elif "booking" in main or "whatsapp" in main:
            issue = "vos clients ne peuvent pas réserver ou commander directement depuis votre site"
        elif "mobile" in main:
            issue = "votre site n'est pas adapté aux téléphones"
        else:
            issue = "quelques points de votre site peuvent être améliorés pour attirer plus de clients"
        msg = f"Bonjour {name}, je suis développeur web. En cherchant des restaurants à Casablanca, j'ai remarqué que {issue}. Je vous ai préparé un petit audit gratuit, je peux vous l'envoyer ?"'''
assert old in text; text=text.replace(old,new,1)

old='if len(digits) >= 9 else ""'
new='if len(digits) >= 9 and s < 80 else ""'
assert old in text; text=text.replace(old,new,1)

open("app.py","w",encoding="utf-8").write(text)
print("French message OK")
