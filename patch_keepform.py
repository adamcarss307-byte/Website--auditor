text=open("app.py",encoding="utf-8").read()

old='    return f"""<!DOCTYPE html>'
new='''    city_val = request.form.get("city","").replace('"',"")
    cat_val = request.form.get("category","dentist")
    return f"""<!DOCTYPE html>'''
assert old in text; text=text.replace(old,new,1)

old='<input name="city" required placeholder='
new='<input name="city" required value="{city_val}" placeholder='
assert old in text; text=text.replace(old,new,1)

old='</main></div></body></html>"""'
new='''</main></div>
    <script>document.querySelector('select[name=category]').value="{cat_val}";</script>
    </body></html>"""'''
assert old in text; text=text.replace(old,new,1)

open("app.py","w",encoding="utf-8").write(text)
print("Keep form OK")
