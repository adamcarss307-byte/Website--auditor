text=open("app.py",encoding="utf-8").read()
old='''    <script>document.querySelector('select[name=category]').value="{cat_val}";</script>'''
new='''    <script>document.querySelector('select[name=category]').value="{cat_val}";
    document.querySelectorAll('.row').forEach(function(row){{
      var a=row.querySelector('a[href*="wa.me"]'); if(!a) return;
      var num=a.href.split('wa.me/')[1].split('?')[0];
      var btn=document.createElement('button'); btn.type='button';
      btn.style.cssText='background:#475569;padding:9px 14px;font-size:14px;margin-left:4px';
      function paint(){{ var done=localStorage.getItem('contacted_'+num);
        btn.textContent=done?'✅ Contacted':'Mark contacted';
        row.style.opacity=done?'0.55':'1'; }}
      btn.onclick=function(){{ if(localStorage.getItem('contacted_'+num)) localStorage.removeItem('contacted_'+num);
        else localStorage.setItem('contacted_'+num,'1'); paint(); }};
      a.parentNode.appendChild(btn); paint();
    }});
    </script>'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Contacted OK")
