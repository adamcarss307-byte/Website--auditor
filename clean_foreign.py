import csv
rows = list(csv.DictReader(open("leads.csv", encoding="utf-8")))
keep = [r for r in rows if not (r.get("phone","").strip().startswith(("+34","+33","+1","+44"))
        or r.get("website","").rstrip("/").endswith((".es",".fr",".be",".ch",".de",".it",".pt",".uk",".us",".ca")))]
with open("leads.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(keep)
print("removed", len(rows)-len(keep), "kept", len(keep))
