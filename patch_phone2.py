text=open("app.py",encoding="utf-8").read()
old='''                resp = requests.post("https://html.duckduckgo.com/html/",
                    data={"q": host + " telephone"},
                    headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
                txt = _re.sub(r"<[^>]+>", " ", resp.text)'''
new='''                stem = host.split(".")[0].replace("-"," ")
                city_q = (request.form.get("city","") or "").split(",")[0].strip()
                txt = ""
                for q in [host + " telephone", stem + " " + city_q + " telephone"]:
                    resp = requests.post("https://html.duckduckgo.com/html/",
                        data={"q": q},
                        headers={"User-Agent":"Mozilla/5.0"}, timeout=20)
                    txt = _re.sub(r"<[^>]+>", " ", resp.text)
                    if _re.search(r"(?:\\+212|0)[\\s.-]?[5-7](?:[\\s.-]?\\d{2}){4}", txt):
                        break'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Phone2 OK")
