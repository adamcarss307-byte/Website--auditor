text=open("app.py",encoding="utf-8").read()
old_start='        wa = (f\'<br><a href="https://wa.me/'
i=text.index(old_start)
j=text.index('else ""',i)+len('else ""')
new='''        is_mobile = digits.startswith("2126") or digits.startswith("2127")
        wa_btn = f'<a href="https://wa.me/{digits}?text={quote(msg)}" target="_blank"><button type="button" style="background:#25d366;padding:9px 14px;font-size:14px">💬 WhatsApp</button></a> ' if is_mobile else ""
        sms_btn = f'<a href="sms:+{digits}?body={quote(msg)}"><button type="button" style="background:#7c3aed;padding:9px 14px;font-size:14px">✉️ SMS</button></a>' if is_mobile else ""
        wa = (f'<br>{wa_btn}<a href="tel:+{digits}"><button type="button" style="background:#2563eb;padding:9px 14px;font-size:14px">📞 Call</button></a> {sms_btn}') if len(digits) >= 9 and s < 80 else ""'''
text=text[:i]+new+text[j:]
open("app.py","w",encoding="utf-8").write(text)
print("Landline OK")
