import csv, os
from datetime import date
import config
from database.db import fetch_query
from services import vaccine_service

os.makedirs(config.REPORT_DIR, exist_ok=True)

def export_children_csv(path=None):
    path = path or os.path.join(config.REPORT_DIR, "children.csv")
    rows = fetch_query("""SELECT c.child_id,c.name,c.dob,c.gender,c.blood_group,c.category,
                                 g.name guardian,l.name locality
                          FROM Child c LEFT JOIN Guardian g ON c.guardian_id=g.guardian_id
                          LEFT JOIN Locality l ON c.locality_id=l.locality_id""")
    with open(path,"w",newline="",encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["ID","Name","DOB","Gender","Blood","Category","Guardian","Locality"])
        for r in rows: w.writerow([r["child_id"],r["name"],r["dob"],r["gender"],r["blood_group"],r["category"],r["guardian"],r["locality"]])
    return path

def export_vaccination_csv(child_id=None, path=None):
    path = path or os.path.join(config.REPORT_DIR, f"vaccinations_{child_id or 'all'}.csv")
    sql = """SELECT c.name child,v.vaccine_name,r.date_given,r.status,r.notes
             FROM Vaccination_Record r JOIN Child c ON r.child_id=c.child_id
             JOIN Vaccine v ON r.vaccine_id=v.vaccine_id"""
    params=()
    if child_id: sql += " WHERE r.child_id=%s"; params=(child_id,)
    rows = fetch_query(sql, params)
    with open(path,"w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["Child","Vaccine","Date","Status","Notes"])
        for r in rows: w.writerow([r["child"],r["vaccine_name"],r["date_given"],r["status"],r["notes"]])
    return path

def export_locality_csv(path=None):
    path = path or os.path.join(config.REPORT_DIR, "locality_coverage.csv")
    rows = vaccine_service.coverage_by_locality()
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Locality", "Children", "Given", "Pending", "Missed"])
        for r in rows:
            w.writerow([r["locality"], r["children"], r["given"], r["pending"], r["missed"]])
    return path

def _pdf_escape(text):
    return str(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

def _write_simple_pdf(path, title, lines):
    """Create a lightweight text-only PDF without external report dependencies."""
    stream_lines = [
        "BT",
        "/F1 18 Tf",
        "50 790 Td",
        f"({_pdf_escape(title)}) Tj",
        "/F1 10 Tf",
        "0 -28 Td",
    ]
    for line in lines:
        stream_lines.append(f"({_pdf_escape(line)}) Tj")
        stream_lines.append("0 -16 Td")
    stream_lines.append("ET")
    stream = "\n".join(stream_lines).encode("latin-1", errors="replace")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
        b"<< /Length " + str(len(stream)).encode() + b" >>\nstream\n" + stream + b"\nendstream",
    ]
    content = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for idx, obj in enumerate(objects, start=1):
        offsets.append(len(content))
        content.extend(f"{idx} 0 obj\n".encode())
        content.extend(obj)
        content.extend(b"\nendobj\n")
    xref_at = len(content)
    content.extend(f"xref\n0 {len(objects)+1}\n0000000000 65535 f \n".encode())
    for off in offsets[1:]:
        content.extend(f"{off:010d} 00000 n \n".encode())
    content.extend(f"trailer << /Size {len(objects)+1} /Root 1 0 R >>\nstartxref\n{xref_at}\n%%EOF\n".encode())
    with open(path, "wb") as f:
        f.write(content)
    return path

def export_child_pdf(child_id, path=None):
    child = fetch_query("""SELECT c.*, g.name guardian, g.contact guardian_contact, l.name locality
                           FROM Child c
                           LEFT JOIN Guardian g ON c.guardian_id=g.guardian_id
                           LEFT JOIN Locality l ON c.locality_id=l.locality_id
                           WHERE c.child_id=%s""", (child_id,))
    if not child:
        raise ValueError("Child not found")
    child = child[0]
    path = path or os.path.join(config.REPORT_DIR, f"child_{child_id}_card.pdf")
    lines = [
        f"Generated: {date.today().isoformat()}",
        f"Child ID: {child['child_id']}",
        f"Name: {child['name']}",
        f"DOB: {child['dob']}  Gender: {child['gender']}  Blood Group: {child['blood_group']}",
        f"Category: {child['category']}  Guardian: {child['guardian']} ({child['guardian_contact']})",
        f"Locality: {child['locality']}",
        "",
        "Vaccination Schedule",
    ]
    for item in vaccine_service.schedule_for_child(child):
        lines.append(f"{item['vaccine_name']} | Due {item['due_date']} | {item['status']}")
    return _write_simple_pdf(path, "Pebble Vaccination Card", lines[:44])

def export_coverage_pdf(path=None):
    path = path or os.path.join(config.REPORT_DIR, "coverage_report.pdf")
    lines = [f"Generated: {date.today().isoformat()}", "", "Coverage by Locality"]
    for row in vaccine_service.coverage_by_locality():
        lines.append(
            f"{row['locality']}: Children {row['children']}, Given {row['given']}, "
            f"Pending {row['pending']}, Missed {row['missed']}"
        )
    return _write_simple_pdf(path, "Pebble Coverage Report", lines[:48])
