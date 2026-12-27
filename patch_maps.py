text=open("app.py",encoding="utf-8").read()
old='''    <button style="background:#0891b2">Find &amp; Scan Businesses</button></form>'''
new='''    <button style="background:#0891b2">Find &amp; Scan Businesses</button>
    <button type="button" style="background:#ea4335" onclick="openMaps()">🗺️ Open in Google Maps</button></form>
    <script>
    function openMaps(){{
      var city=document.querySelector('input[name=city]').value.trim();
      var cat=document.querySelector('select[name=category]').value;
      var terms={{dentist:'dentiste',doctor:'medecin',restaurant:'restaurant',cafe:'cafe',hotel:'hotel',lawyer:'avocat',salon:'salon de coiffure',gym:'salle de sport',real_estate:'agence immobiliere',car_repair:'garage automobile'}};
      if(!city){{alert('Enter a city first');return;}}
      var q=encodeURIComponent((terms[cat]||cat)+' '+city);
      window.open('https://www.google.com/maps/search/'+q,'_blank');
    }}
    </script>'''
assert old in text
text=text.replace(old,new,1)
open("app.py","w",encoding="utf-8").write(text)
print("Maps OK")
