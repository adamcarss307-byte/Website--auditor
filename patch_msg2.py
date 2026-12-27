text=open("app.py",encoding="utf-8").read()

old='        msg = f"Bonjour {name}, je suis développeur web. En cherchant des restaurants à Casablanca,'
new='''        city = (request.form.get("city","") or "votre ville").split(",")[0].strip()
        activity = {"dentist":"des dentistes","doctor":"des cabinets médicaux",
            "restaurant":"des restaurants","cafe":"des cafés","hotel":"des hôtels",
            "lawyer":"des avocats","salon":"des salons","gym":"des salles de sport",
            "real_estate":"des agences immobilières","car_repair":"des garages"
            }.get(request.form.get("category",""), "des établissements")
        msg = f"Bonjour {name}, je suis développeur web. En cherchant {activity} à {city},'''
assert old in text; text=text.replace(old,new,1)

old='        rows += f"""<div class="row">'
new='''        msg_html = f'<div class="msg">{msg}{wa}</div>' if s < 80 else ""
        rows += f"""<div class="row">'''
assert old in text; text=text.replace(old,new,1)

old='<div class="msg">{msg}{wa}</div></div>'
new='{msg_html}</div>'
assert old in text; text=text.replace(old,new,1)

open("app.py","w",encoding="utf-8").write(text)
print("Message fixes OK")
