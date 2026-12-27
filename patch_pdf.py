text=open("app.py",encoding="utf-8").read()

old='Download Leads CSV</button></a></form></div>'
new='Download Leads CSV</button></a> <a href="/leads.pdf"><button type="button" style="background:#7c3aed">Download PDF Report</button></a></form></div>'
assert old in text and "/leads.pdf" not in text
text=text.replace(old,new,1)

route=r'''
@app.route("/leads.pdf")
def download_pdf():
    if not os.path.exists("leads.csv"):
        return "No leads yet. Run a scan first.", 404
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib import colors

    with open("leads.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    rows.sort(key=lambda r: int(r["score"]))

    styles = getSampleStyleSheet()
    story = [Paragraph("LeadAudit Pro - Website Audit Report", styles["Title"]),
             Paragraph(f"{len(rows)} websites checked · Weakest first", styles["Normal"]),
             Spacer(1, 6*mm)]
    data = [["Website", "Score", "Phone", "Email", "Main problems"]]
    for r in rows:
        data.append([
            Paragraph(r["website"], styles["Normal"]),
            r["score"] + "/100",
            Paragraph(r["phone"] or "-", styles["Normal"]),
            Paragraph(r["email"] or "-", styles["Normal"]),
            Paragraph(r["problems"] or "No major problems", styles["Normal"]),
        ])
    table = Table(data, colWidths=[38*mm, 16*mm, 28*mm, 32*mm, 66*mm], repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#071a38")),
        ("TEXTCOLOR", (0,0), (-1,0), colors.white),
        ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
        ("GRID", (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f1f5f9")]),
        ("TOPPADDING", (0,0), (-1,-1), 6),
        ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(table)
    buf = io.BytesIO()
    SimpleDocTemplate(buf, pagesize=A4, leftMargin=12*mm, rightMargin=12*mm).build(story)
    buf.seek(0)
    return send_file(buf, as_attachment=True, download_name="leads-report.pdf", mimetype="application/pdf")

'''
marker="# ============================================================\n# Run application"
assert marker in text
text=text.replace(marker, route+marker,1)
open("app.py","w",encoding="utf-8").write(text)
print("PDF added OK")
