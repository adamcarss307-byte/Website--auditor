import re
s = open("app.py", encoding="utf-8").read()

s = s.replace(
 ".nav div{{padding:12px;",
 ".nav a{{display:block;text-decoration:none;padding:12px;", 1)
s = s.replace(
 '<div class="nav"><div class="active">▦ Dashboard</div><div>⌕ Find Businesses</div><div>⌂ Audits</div><div>▥ Reports</div><div>♟ Leads</div><div>⚙ Settings</div></div>',
 '<div class="nav"><a class="active" href="/">▦ Dashboard</a><a href="#find">⌕ Find Businesses</a><a href="#scan">⌂ Audits</a><a href="/leads.pdf">▥ Reports</a><a href="/leads.csv">♟ Leads</a><a href="#add">⚙ Add Lead</a></div>', 1)

s = s.replace('<div class="panel" style="margin-bottom:16px"><h2>⌕ Find Businesses</h2>',
              '<div class="panel" id="find" style="margin-bottom:16px"><h2>⌕ Find Businesses</h2>', 1)
s = s.replace('<div class="panel"><h2>+ New Scan</h2>',
              '<div class="panel" id="scan"><h2>+ New Scan</h2>', 1)
s = s.replace('<div class="panel" style="margin-top:16px"><h2>➕ Add Lead Manually',
              '<div class="panel" id="add" style="margin-top:16px"><h2>➕ Add Lead Manually', 1)

for v in ["dentist","doctor","restaurant","cafe","hotel","lawyer","salon","gym","real_estate","car_repair"]:
    s = s.replace(f'<option value="{v}">',
                  f'<option value="{v}" {{"selected" if cat_val=="{v}" else ""}}>', 1)

open("app.py", "w", encoding="utf-8").write(s)
print("patched")
