text=open("app.py",encoding="utf-8").read()
old='''        for site in sites:
            try:
                d = run_audit(site)
                probs = [p["problem"] for p in d["problems"]]
                results.append({"url": d["final_url"], "score": d["score"], "problems": probs, "phone": d.get("phone",""), "email": d.get("email",""), "social": d.get("social",""), "booking": d.get("booking",False)})
            except Exception as e:
                err = str(e).lower()
                if "certificate" in err or "ssl" in err:
                    msg = "SSL certificate problem"
                elif "timed out" in err or "timeout" in err:
                    msg = "Website is too slow / timeout"
                elif "name resolution" in err or "failed to resolve" in err:
                    msg = "Domain not found"
                else:
                    msg = "Website unreachable or blocked"
                results.append({"url": site, "score": 0, "problems": [msg]})'''
new='''        def audit_one(site):
            try:
                d = run_audit(site)
                probs = [p["problem"] for p in d["problems"]]
                return {"url": d["final_url"], "score": d["score"], "problems": probs, "phone": d.get("phone",""), "email": d.get("email",""), "social": d.get("social",""), "booking": d.get("booking",False)}
            except Exception as e:
                err = str(e).lower()
                if "certificate" in err or "ssl" in err:
                    msg = "SSL certificate problem"
                elif "timed out" in err or "timeout" in err:
                    msg = "Website is too slow / timeout"
                elif "name resolution" in err or "failed to resolve" in err:
                    msg = "Domain not found"
                else:
                    msg = "Website unreachable or blocked"
                return {"url": site, "score": 0, "problems": [msg]}
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=8) as ex:
            results = list(ex.map(audit_one, sites))'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Speed OK")
