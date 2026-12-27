text=open("app.py",encoding="utf-8").read()
old='        if site and host and host not in seen:'
new='''        chains = ("accor", "hilton", "marriott", "ibis", "novotel", "sofitel",
                  "hyatt", "radisson", "sheraton", "kenzi", "mogador", "booking.com")
        if site and host and host not in seen and not any(c in host for c in chains):'''
assert old in text
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Chain filter OK")
