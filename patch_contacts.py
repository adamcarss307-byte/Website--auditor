text=open("app.py",encoding="utf-8").read()

old="    sites, seen = [], set()"
new="    sites, seen, contacts = [], set(), {}"
assert old in text; text=text.replace(old,new,1)

old="""            seen.add(host)
            sites.append(site)"""
new="""            seen.add(host)
            sites.append(site)
            contacts[host] = {"name": t.get("name",""),
                "phone": t.get("phone") or t.get("contact:phone",""),
                "email": t.get("email") or t.get("contact:email","")}"""
assert old in text; text=text.replace(old,new,1)

old="        if len(sites) >= limit:\n            break\n    return sites"
new="""        if len(sites) >= limit:
            break
    import json
    with open("osm_contacts.json","w",encoding="utf-8") as f:
        json.dump(contacts,f,ensure_ascii=False)
    return sites"""
assert old in text; text=text.replace(old,new,1)

old='        results.sort(key=lambda x: x["score"])'
new='''        results.sort(key=lambda x: x["score"])
        try:
            import json
            with open("osm_contacts.json",encoding="utf-8") as f:
                osm = json.load(f)
        except Exception:
            osm = {}
        for r in results:
            host = urlparse(r["url"] if "://" in r["url"] else "https://"+r["url"]).netloc.lower()
            host = host[4:] if host.startswith("www.") else host
            c = osm.get(host,{})
            r["name"] = c.get("name","")
            r["phone"] = r.get("phone") or c.get("phone","")
            r["email"] = r.get("email") or c.get("email","")'''
assert old in text; text=text.replace(old,new,1)

old="<div><b>{r['url']}</b>"
new="<div><b>{r.get('name') or r['url']}</b><br><small>{r['url']}</small>"
assert old in text; text=text.replace(old,new,1)

open("app.py","w",encoding="utf-8").write(text)
print("OSM contacts OK")
