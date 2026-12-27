text=open("app.py",encoding="utf-8").read()

helper=r'''
def find_business_websites(city, category, limit=10):
    tags = {
        "dentist": ['"amenity"="dentist"'],
        "doctor": ['"amenity"="doctors"', '"amenity"="clinic"'],
        "restaurant": ['"amenity"="restaurant"'],
        "cafe": ['"amenity"="cafe"'],
        "hotel": ['"tourism"="hotel"'],
        "lawyer": ['"office"="lawyer"'],
        "salon": ['"shop"="hairdresser"', '"shop"="beauty"'],
        "gym": ['"leisure"="fitness_centre"'],
        "real_estate": ['"office"="estate_agent"'],
        "car_repair": ['"shop"="car_repair"'],
    }[category]
    headers = {"User-Agent": "LeadAuditPro/1.0"}
    geo = requests.get("https://nominatim.openstreetmap.org/search",
        params={"q": city, "format": "json", "limit": 1},
        headers=headers, timeout=15).json()
    if not geo:
        return []
    lat, lon = geo[0]["lat"], geo[0]["lon"]
    parts = []
    for tag in tags:
        for key in ("website", "contact:website"):
            parts.append(f'nwr[{tag}]["{key}"](around:15000,{lat},{lon});')
    query = "[out:json][timeout:25];(" + "".join(parts) + ");out tags center 50;"
    data = requests.post("https://overpass-api.de/api/interpreter",
        data={"data": query}, headers=headers, timeout=35).json()
    sites, seen = [], set()
    for el in data.get("elements", []):
        t = el.get("tags", {})
        site = t.get("website") or t.get("contact:website") or ""
        host = urlparse(site if "://" in site else "https://" + site).netloc.lower()
        host = host[4:] if host.startswith("www.") else host
        if site and host and host not in seen:
            seen.add(host)
            sites.append(site)
        if len(sites) >= limit:
            break
    return sites

'''
marker='@app.route("/dashboard", methods=["GET", "POST"])'
assert marker in text and "find_business_websites" not in text
text=text.replace(marker, helper+marker, 1)

old='        sites = [s.strip() for s in request.form.get("sites", "").splitlines() if s.strip()][:20]'
new='''        if request.form.get("action") == "find":
            try:
                sites = find_business_websites(request.form.get("city","").strip(),
                                               request.form.get("category","dentist"))
            except Exception:
                sites = []
        else:
            sites = [s.strip() for s in request.form.get("sites", "").splitlines() if s.strip()][:20]'''
assert old in text
text=text.replace(old,new,1)

old='<div class="panel"><h2>+ New Scan</h2>'
form='''<div class="panel" style="margin-bottom:16px"><h2>⌕ Find Businesses</h2>
    <form method="post"><input type="hidden" name="action" value="find">
    <input name="city" required placeholder="City, e.g. Casablanca, Morocco" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px;margin-bottom:10px">
    <select name="category" style="width:100%;padding:13px;border:1px solid #cbd5e1;border-radius:12px;font-size:16px">
    <option value="dentist">Dentists</option><option value="doctor">Doctors / Clinics</option>
    <option value="restaurant">Restaurants</option><option value="cafe">Cafes</option>
    <option value="hotel">Hotels</option><option value="lawyer">Lawyers</option>
    <option value="salon">Salons</option><option value="gym">Gyms</option>
    <option value="real_estate">Real Estate</option><option value="car_repair">Car Repair</option></select>
    <button style="background:#0891b2">Find &amp; Scan Businesses</button></form>
    <small>Free OpenStreetMap search · up to 10 websites · may take a minute</small></div>
    <div class="panel"><h2>+ New Scan</h2>'''
assert old in text
text=text.replace(old,form,1)
open("app.py","w",encoding="utf-8").write(text)
print("Find Businesses added OK")
