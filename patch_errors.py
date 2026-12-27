text=open("app.py",encoding="utf-8").read()
old='''            except Exception as e:
                results.append({"url": site, "score": 0, "problems": [f"Down/blocked: {e}"]})'''
new='''            except Exception as e:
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
assert old in text
open("app.py","w",encoding="utf-8").write(text.replace(old,new,1))
print("Errors fixed OK")
