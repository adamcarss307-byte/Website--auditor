text=open("app.py",encoding="utf-8").read()
fixes=[
 ("Votre sourire, notre priorite a","Votre sourire, notre priorité à"),
 ("Dentiste a {city}","Dentiste à {city}"),
 ("des soins dentaires de qualite","des soins dentaires de qualité"),
 ("Facettes en ceramique","Facettes en céramique"),
 ("Protheses","Prothèses"),
 ("equipement de derniere generation","équipement de dernière génération"),
 ("facile d'acces, au coeur de","facile d'accès, au cœur de"),
 ("Maquette de demonstration","Maquette de démonstration"),
]
for a,b in fixes:
    text=text.replace(a,b)
old="    .float{{position:fixed;"
new="    @media(max-width:640px){{.hero h1{{font-size:30px}}.logo{{font-size:17px}}header .btn{{padding:9px 13px;font-size:14px}}}}\n    .float{{position:fixed;"
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Demo2 OK")
