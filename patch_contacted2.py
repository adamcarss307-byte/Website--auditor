text=open("app.py",encoding="utf-8").read()
text=text.replace(
"""var a=row.querySelector('a[href*="wa.me"]'); if(!a) return;
      var num=a.href.split('wa.me/')[1].split('?')[0];""",
"""var a=row.querySelector('a[href^="tel:"]'); if(!a) return;
      var num=a.href.replace('tel:+','');""",1)
open("app.py","w",encoding="utf-8").write(text)
print("Contacted2 OK")
