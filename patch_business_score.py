text=open("app.py",encoding="utf-8").read()

old='    data["booking"] = any(w in lower for w in ["book now","booking","appointment","order online","whatsapp","wa.me"])'
new=old+'\n    data["mobile"] = \'name="viewport"\' in lower'
assert old in text and 'data["mobile"]' not in text
text=text.replace(old,new,1)

old2='''    # Generate problems
    data["problems"] = create_problems(data)

    return data'''
new2='''    # Generate problems
    data["problems"] = create_problems(data)

    business_checks = [
        (bool(data["phone"]), 15, "No phone number found", "Add a clickable phone / WhatsApp button."),
        (bool(data["email"]), 10, "No email found", "Add a visible contact email."),
        (data["booking"], 15, "No booking / order / WhatsApp found", "Add online booking or WhatsApp ordering."),
        (bool(data["social"]), 10, "No social links found", "Link Instagram / Facebook."),
        (data["mobile"], 15, "Not mobile friendly", "Add responsive mobile design."),
    ]
    for ok, points, problem, solution in business_checks:
        if not ok:
            data["score"] -= points
            data["problems"].append({"problem": problem, "solution": solution, "priority": "High"})
    data["score"] = max(data["score"], 0)

    return data'''
assert old2 in text
text=text.replace(old2,new2,1)
open("app.py","w",encoding="utf-8").write(text)
print("Business score added OK")
