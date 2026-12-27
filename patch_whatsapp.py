text=open("app.py",encoding="utf-8").read()

old='        contact = f"📞 {r.get(\'phone\') or \'No phone\'}'
new='''        digits = "".join(ch for ch in (r.get("phone") or "") if ch.isdigit())
        if digits.startswith("0"):
            digits = "212" + digits[1:]
        from urllib.parse import quote
        wa = f'<br><a href="https://wa.me/{digits}?text={quote(msg)}" target="_blank"><button type="button" style="background:#25d366;padding:9px 14px;font-size:14px">💬 Send on WhatsApp</button></a>' if len(digits) >= 9 else ""
        contact = f"📞 {r.get('phone') or 'No phone'}'''
assert old in text; text=text.replace(old,new,1)

old='<div class="msg">{msg}</div>'
new='<div class="msg">{msg}{wa}</div>'
assert old in text; text=text.replace(old,new,1)

open("app.py","w",encoding="utf-8").write(text)
print("WhatsApp button OK")
