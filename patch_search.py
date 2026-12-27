s = open("app.py", encoding="utf-8").read()

old = """<div class="panel" style="margin-top:16px"><h2>Recent Audits</h2>{rows or 'No scans yet.'}</div>"""
new = """<div class="panel" style="margin-top:16px"><h2>Recent Audits</h2><input id="leadSearch" placeholder="🔎 Search name, phone, city, problem..." style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px"><div id="searchCount"></div>{rows or 'No scans yet.'}</div>"""
assert old in s
s = s.replace(old, new, 1)

anchor = """<script>document.querySelector('select[name=category]').value="{cat_val}";"""
js = anchor + """
    var searchBox=document.getElementById('leadSearch');
    if(searchBox){{
      searchBox.oninput=function(){{
        var q=searchBox.value.trim().toLowerCase(), shown=0;
        document.querySelectorAll('.row').forEach(function(row){{
          var hit=!q || row.textContent.toLowerCase().indexOf(q)>-1;
          row.style.display=hit?'':'none';
          if(hit) shown++;
        }});
        document.getElementById('searchCount').textContent=q?shown+' result(s)':'';
      }};
    }}"""
assert anchor in s
s = s.replace(anchor, js, 1)
open("app.py", "w", encoding="utf-8").write(s)
print("patched")
