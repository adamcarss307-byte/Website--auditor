text=open("app.py",encoding="utf-8").read()
old='''wa = f'<br><a href="https://wa.me/{digits}?text={quote(msg)}" target="_blank"><button type="button" style="background:#25d366;padding:9px 14px;font-size:14px">💬 Send on WhatsApp</button></a>' if len(digits) >= 9 and s < 80 else ""'''
new='''wa = (f'<br><a href="https://wa.me/{digits}?text={quote(msg)}" target="_blank"><button type="button" style="background:#25d366;padding:9px 14px;font-size:14px">💬 WhatsApp</button></a> '
              f'<a href="tel:+{digits}"><button type="button" style="background:#2563eb;padding:9px 14px;font-size:14px">📞 Call</button></a> '
              f'<a href="sms:+{digits}?body={quote(msg)}"><button type="button" style="background:#7c3aed;padding:9px 14px;font-size:14px">✉️ SMS</button></a>') if len(digits) >= 9 and s < 80 else ""'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Call SMS OK")
