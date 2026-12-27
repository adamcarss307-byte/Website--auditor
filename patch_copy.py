s = open("app.py", encoding="utf-8").read()
anchor = "    var searchBox=document.getElementById('leadSearch');"
js = """    document.querySelectorAll('.msg').forEach(function(box){{
      var text=box.childNodes[0] ? box.childNodes[0].textContent.trim() : '';
      if(!text) return;
      var btn=document.createElement('button'); btn.type='button';
      btn.textContent='📋 Copy';
      btn.style.cssText='background:#0f766e;padding:9px 14px;font-size:14px;margin-left:4px';
      btn.onclick=function(){{
        function done(){{ btn.textContent='✅ Copied'; setTimeout(function(){{btn.textContent='📋 Copy';}},1500); }}
        if(navigator.clipboard && navigator.clipboard.writeText){{
          navigator.clipboard.writeText(text).then(done).catch(function(){{ fallback(); }});
        }} else fallback();
        function fallback(){{
          var ta=document.createElement('textarea'); ta.value=text;
          document.body.appendChild(ta); ta.select();
          try{{ document.execCommand('copy'); done(); }}catch(e){{}}
          ta.remove();
        }}
      }};
      box.appendChild(btn);
    }});
""" + anchor
assert anchor in s and "📋 Copy" not in s
s = s.replace(anchor, js, 1)
open("app.py", "w", encoding="utf-8").write(s)
print("patched")
