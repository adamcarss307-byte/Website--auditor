s = open("app.py", encoding="utf-8").read()

anchor = "    document.querySelectorAll('.row').forEach(function(row){{\n      var a=row.querySelector('a[href^=\"tel:\"]');"
counter = """    var counter=document.createElement('div');
    counter.style.cssText='font-weight:bold;margin:8px 0;color:#0f766e';
    if(firstRow) firstRow.parentNode.insertBefore(counter,firstRow);
    function updateCounter(){{
      var today=new Date().toISOString().slice(0,10), totalC=0, todayC=0;
      for(var i=0;i<localStorage.length;i++){{
        var k=localStorage.key(i);
        if(k && k.indexOf('contacted_')===0){{ totalC++; if(localStorage.getItem(k)===today) todayC++; }}
      }}
      counter.textContent='📩 Contacted today: '+todayC+' · Total contacted: '+totalC;
    }}
""" + anchor
assert anchor in s
s = s.replace(anchor, counter, 1)

old = "else localStorage.setItem('contacted_'+num,'1'); paint(); }};"
new = "else localStorage.setItem('contacted_'+num,new Date().toISOString().slice(0,10)); paint(); updateCounter(); }};"
assert old in s
s = s.replace(old, new, 1)

s = s.replace("      a.parentNode.appendChild(btn); paint();",
              "      a.parentNode.appendChild(btn); paint(); updateCounter();", 1)

open("app.py", "w", encoding="utf-8").write(s)
print("patched")
