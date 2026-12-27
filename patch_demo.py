text=open("app.py",encoding="utf-8").read()
route='''
@app.route("/demo")
def demo():
    name = request.args.get("name","Centre Dentaire").strip() or "Centre Dentaire"
    phone = request.args.get("phone","").strip()
    city = request.args.get("city","Agadir").strip() or "Agadir"
    digits = "".join(c for c in phone if c.isdigit())
    if digits.startswith("0"):
        digits = "212" + digits[1:]
    wa = "https://wa.me/" + digits if digits else "#"
    services = ["Implantologie","Blanchiment dentaire","Orthodontie","Facettes en ceramique","Protheses","Urgences dentaires"]
    cards = "".join(f"<div class='card'><h3>{s}</h3><p>Des soins modernes, sans douleur, avec un equipement de derniere generation.</p></div>" for s in services)
    return f"""<!doctype html><html lang="fr"><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1">
    <title>{name} - Dentiste a {city}</title>
    <style>
    body{{margin:0;font-family:Arial,sans-serif;color:#0f172a;background:#f8fafc}}
    header{{background:#fff;padding:16px 5%;display:flex;justify-content:space-between;align-items:center;position:sticky;top:0;box-shadow:0 2px 10px #0001}}
    .logo{{font-size:22px;font-weight:800;color:#0891b2}}
    .btn{{background:#0891b2;color:#fff;padding:12px 20px;border-radius:99px;text-decoration:none;font-weight:700;display:inline-block}}
    .wa{{background:#25d366}}
    .hero{{padding:70px 5%;text-align:center;background:linear-gradient(135deg,#ecfeff,#f0fdf4)}}
    .hero h1{{font-size:42px;margin:0 0 14px}}
    .hero p{{font-size:19px;color:#475569;max-width:650px;margin:0 auto 26px}}
    .stars{{color:#f59e0b;font-size:22px}}
    section{{padding:50px 5%;max-width:1100px;margin:auto}}
    .grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:18px}}
    .card{{background:#fff;padding:24px;border-radius:18px;box-shadow:0 4px 18px #0001}}
    .card h3{{color:#0891b2;margin-top:0}}
    footer{{background:#0f172a;color:#fff;text-align:center;padding:34px 5%}}
    .float{{position:fixed;right:18px;bottom:18px;background:#25d366;color:#fff;padding:15px 20px;border-radius:99px;text-decoration:none;font-weight:800;box-shadow:0 8px 24px #0003}}
    </style></head><body>
    <header><div class="logo">🦷 {name}</div><a class="btn" href="{wa}">Prendre rendez-vous</a></header>
    <div class="hero"><div class="stars">★★★★★</div>
    <h1>Votre sourire, notre priorite a {city}</h1>
    <p>{name} vous accueille dans un cadre moderne et confortable, avec des soins dentaires de qualite pour toute la famille.</p>
    <a class="btn wa" href="{wa}">💬 WhatsApp</a>
    <a class="btn" href="tel:{phone}">📞 {phone}</a></div>
    <section><h2>Nos services</h2><div class="grid">{cards}</div></section>
    <section><h2>Pourquoi nous choisir ?</h2><div class="grid">
    <div class="card"><h3>⭐ Avis Google</h3><p>Des centaines de patients satisfaits nous font confiance.</p></div>
    <div class="card"><h3>🕐 Horaires</h3><p>Lundi - Vendredi : 9h-13h / 15h-19h<br>Samedi : 9h-13h</p></div>
    <div class="card"><h3>📍 {city}</h3><p>Un cabinet facile d'acces, au coeur de {city}.</p></div>
    </div></section>
    <footer><h2>{name}</h2><p>{city} · {phone}</p><p><small>Maquette de demonstration</small></p></footer>
    <a class="float" href="{wa}">💬 WhatsApp</a>
    </body></html>"""

'''
anchor='@app.route("/add-lead"'
assert anchor in text
text=text.replace(anchor, route + anchor, 1)
open("app.py","w",encoding="utf-8").write(text)
print("Demo OK")
