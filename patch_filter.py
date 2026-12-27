text=open("app.py",encoding="utf-8").read()
old="""    document.querySelectorAll('.row').forEach(function(row){{"""
new="""    var firstRow=document.querySelector('.row');
    if(firstRow){{
      var fb=document.createElement('button'); fb.type='button';
      fb.textContent='🎯 Show leads only';
      fb.style.cssText='background:#0f766e;padding:10px 16px;font-size:15px;margin:10px 0';
      var on=false;
      fb.onclick=function(){{ on=!on; fb.textContent=on?'Show all':'🎯 Show leads only';
        document.querySelectorAll('.row').forEach(function(row){{
          var m=row.textContent.match(/(\\d+)\\/100/);
          var score=m?parseInt(m[1]):100;
          var contacted=row.style.opacity==='0.55';
          row.style.display=(on && (score>=80 || contacted))?'none':'';
        }});
      }};
      firstRow.parentNode.insertBefore(fb,firstRow);
    }}
    document.querySelectorAll('.row').forEach(function(row){{"""
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Filter OK")
