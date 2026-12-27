text=open("app.py",encoding="utf-8").read()
# reject fake numbers in DDG finder
text=text.replace('''                    if len(d) == 10:
                        found.append(d)''',
'''                    if len(d) == 10 and len(set(d[2:])) > 2:
                        found.append(d)''',1)
# weak = below 80, same as leads
text=text.replace('weak = sum(1 for r in results if r["score"] < 60)',
                  'weak = sum(1 for r in results if r["score"] < 80)',1)
open("app.py","w",encoding="utf-8").write(text)
print("Fake OK")
