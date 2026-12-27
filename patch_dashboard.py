code = r'''
# ============================================================
# LeadAudit Pro Dashboard
# ============================================================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():
    results = []
    if request.method == "POST":
        sites = [s.strip() for s in request.form.get("sites", "").splitlines() if s.strip()][:20]
        for site in sites:
            try:
                d = run_audit(site)
                probs = [p["problem"] for p in d["problems"]]
                results.append({"url": d["final_url"], "score": d["score"], "problems": probs})
            except Exception as e:
                results.append({"url": site, "score": 0, "problems": [f"Down/blocked: {e}"]})
        results.sort(key=lambda x: x["score"])

    total = len(results)
    weak = sum(1 for r in results if r["score"] < 60)
    avg = round(sum(r["score"] for r in results) / total) if total else 0

    rows = ""
    for r in results:
        s = r["score"]
        color = "#e11d48" if s < 50 else "#f59e0b" if s < 80 else "#16a34a"
        label = "Needs Work" if s < 50 else "Fair" if s < 80 else "Excellent"
        main = r["problems"][0].lower() if r["problems"] else "your website"
        msg = f"Hi, I checked {r['url']} and noticed: {main}. This may be costing you customers. I made a short audit report, want me to send it?"
        rows += f"""<div class="row"><div><b>{r['url']}</b><br><small>{', '.join(r['problems']) or 'No major problems'}</small>
        <div class="msg">{msg}</div></div>
        <div><b style="color:{color}">{s}/100</b><div class="bar"><div style="width:{s}%;background:{color}"></div></div></div>
        <div>{len(r['problems'])} issues</div>
        <div class="badge" style="background:{color}22;color:{color}">{label}</div></div>"""

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width,initial-scale=1"><title>LeadAudit Pro</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;font-family:sans-serif;background:#eef3fa;color:#0f1c33}}
    .app{{display:flex;min-height:100vh}}.side{{width:205px;background:#071a38;color:#fff;padding:22px 14px;flex:none}}
    .logo{{font-size:22px;font-weight:900;margin-bottom:28px}}.logo span{{color:#38bdf8}}
    .nav div{{padding:12px;border-radius:10px;margin:6px 0;color:#cbd5e1}}.nav .active{{background:#075bd6;color:#fff;font-weight:bold}}
    .main{{flex:1;padding:22px;max-width:1050px}}
    .stats{{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:18px 0}}
    .stat,.panel{{background:#fff;border-radius:18px;padding:18px;box-shadow:0 4px 18px #0f172a14}}
    .stat b{{font-size:32px;display:block}}.stat small{{color:#64748b}}
    textarea{{width:100%;height:110px;border:1px solid #cbd5e1;border-radius:14px;padding:13px;font-size:16px}}
    button{{background:#075bd6;color:#fff;border:0;border-radius:12px;padding:13px 20px;font-weight:bold;font-size:16px;margin-top:12px}}
    .row{{display:grid;grid-template-columns:1fr 110px 70px 110px;gap:12px;align-items:center;padding:16px 0;border-bottom:1px solid #e2e8f0}}
    .bar{{height:8px;background:#e2e8f0;border-radius:99px}}.bar div{{height:100%;border-radius:99px}}
    .badge{{border-radius:99px;padding:6px 10px;text-align:center;font-size:13px;font-weight:bold}}
    .msg{{background:#eff6ff;border-radius:10px;padding:10px;margin-top:8px;font-size:14px}}
    @media(max-width:700px){{.side{{display:none}}.stats{{grid-template-columns:1fr 1fr}}.row{{grid-template-columns:1fr 85px}}}}
    </style></head><body><div class="app">
    <aside class="side"><div class="logo">LeadAudit <span>Pro</span></div>
    <div class="nav"><div class="active">▦ Dashboard</div><div>⌕ Find Businesses</div><div>⌂ Audits</div><div>▥ Reports</div><div>♟ Leads</div><div>⚙ Settings</div></div></aside>
    <main class="main"><h1>Website Audit Dashboard</h1>
    <p>Scanned {total} businesses · {weak} weak websites found</p>
    <div class="stats">
    <div class="stat"><small>Businesses Scanned</small><b>{total}</b></div>
    <div class="stat"><small>Weak Websites</small><b>{weak}</b></div>
    <div class="stat"><small>Avg. Score</small><b>{avg}/100</b></div>
    <div class="stat"><small>New Leads</small><b>{weak}</b></div></div>
    <div class="panel"><h2>+ New Scan</h2>
    <form method="post"><textarea name="sites" placeholder="example.com&#10;wikipedia.org&#10;joespizza.com"></textarea>
    <button>Start Scan</button></form></div>
    <div class="panel" style="margin-top:16px"><h2>Recent Audits</h2>{rows or 'No scans yet.'}</div>
    </main></div></body></html>"""

'''
text = open("app.py", encoding="utf-8").read()
marker = "# ============================================================\n# Run application"
assert "/dashboard" not in text, "Dashboard already added"
assert marker in text, "Marker not found"
open("app.py", "w", encoding="utf-8").write(text.replace(marker, code + marker))
print("Dashboard added OK")
