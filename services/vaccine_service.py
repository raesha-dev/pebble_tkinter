from datetime import date
from database.db import fetch_query, execute_query
from utils.helpers import parse_date, due_date

def all_vaccines(): return fetch_query("SELECT * FROM Vaccine ORDER BY recommended_age")
def add_vaccine(name, age):
    if not name:
        raise ValueError("Vaccine name is required")
    return execute_query("INSERT INTO Vaccine(vaccine_name,recommended_age) VALUES(%s,%s)",(name,int(age)))
def update_vaccine(vid,name,age):
    execute_query("UPDATE Vaccine SET vaccine_name=%s,recommended_age=%s WHERE vaccine_id=%s",(name,int(age),vid))
def delete_vaccine(vid):
    execute_query("DELETE FROM Vaccine WHERE vaccine_id=%s",(vid,))

def record_vaccination(child_id, vaccine_id, date_given, status, proof, notes):
    rows = fetch_query("""SELECT record_id FROM Vaccination_Record
                          WHERE child_id=%s AND vaccine_id=%s ORDER BY record_id DESC LIMIT 1""",
                       (child_id, vaccine_id))
    if rows:
        execute_query("""UPDATE Vaccination_Record
                         SET date_given=%s,status=%s,proof_image=%s,notes=%s
                         WHERE record_id=%s""",
                      (date_given, status, proof, notes, rows[0]["record_id"]))
        return rows[0]["record_id"]
    return execute_query("""INSERT INTO Vaccination_Record(child_id,vaccine_id,date_given,status,proof_image,notes)
                            VALUES(%s,%s,%s,%s,%s,%s)""",
                         (child_id,vaccine_id,date_given,status,proof,notes))

def update_record(record_id, date_given, status, proof, notes):
    execute_query("""UPDATE Vaccination_Record
                     SET date_given=%s,status=%s,proof_image=%s,notes=%s WHERE record_id=%s""",
                  (date_given, status, proof, notes, record_id))

def delete_record(record_id):
    execute_query("DELETE FROM Vaccination_Record WHERE record_id=%s", (record_id,))

def history(child_id):
    return fetch_query("""SELECT r.*, v.vaccine_name FROM Vaccination_Record r
                          JOIN Vaccine v ON r.vaccine_id=v.vaccine_id
                          WHERE r.child_id=%s ORDER BY r.date_given""", (child_id,))

def schedule_for_child(child):
    """Compute schedule based on DOB and recorded vaccinations."""
    vaccines = all_vaccines()
    given = {r["vaccine_id"]: r for r in history(child["child_id"])}
    today = date.today()
    out = []
    for v in vaccines:
        rec = given.get(v["vaccine_id"])
        due = due_date(child["dob"], v["recommended_age"])
        if rec and rec["status"] == "Given":
            status = "Given"
        elif today < due:
            status = "Upcoming"
        elif (today - due).days <= 30:
            status = "Pending"
        else:
            status = "Missed"
        out.append({"vaccine_id":v["vaccine_id"],"vaccine_name":v["vaccine_name"],
                    "due_date":due,"status":status})
    return out

def dashboard_counts():
    children = fetch_query("SELECT * FROM Child")
    total = len(children)
    fully = 0
    pending = 0
    missed = 0
    orphan = 0
    migrant = 0
    for ch in fetch_query("SELECT * FROM Child"):
        child_pending = child_missed = 0
        category = (ch.get("category") or "").lower()
        if "orphan" in category:
            orphan += 1
        if "migrant" in category:
            migrant += 1
        for s in schedule_for_child(ch):
            if s["status"] == "Pending":
                pending += 1
                child_pending += 1
            elif s["status"] == "Missed":
                missed += 1
                child_missed += 1
        if total and not child_pending and not child_missed and all(
            s["status"] == "Given" for s in schedule_for_child(ch)
        ):
            fully += 1
    return {"total":total,"fully":fully,"pending":pending,"missed":missed,
            "orphan":orphan,"migrant":migrant}

def pending_rows():
    rows = []
    for ch in fetch_query("""SELECT c.*, g.name guardian_name, l.name locality_name
                             FROM Child c
                             LEFT JOIN Guardian g ON c.guardian_id=g.guardian_id
                             LEFT JOIN Locality l ON c.locality_id=l.locality_id"""):
        for s in schedule_for_child(ch):
            if s["status"] in ("Pending", "Missed", "Upcoming"):
                rows.append({**s, "child_id": ch["child_id"], "child_name": ch["name"],
                             "guardian_name": ch.get("guardian_name") or "",
                             "locality_name": ch.get("locality_name") or ""})
    return rows

def coverage_by_locality():
    children = fetch_query("""SELECT c.*, COALESCE(l.name,'Unassigned') locality_name
                              FROM Child c LEFT JOIN Locality l ON c.locality_id=l.locality_id""")
    coverage = {}
    for child in children:
        label = child["locality_name"]
        coverage.setdefault(label, {"locality": label, "children": 0, "given": 0, "pending": 0, "missed": 0})
        coverage[label]["children"] += 1
        for item in schedule_for_child(child):
            key = item["status"].lower()
            if key in coverage[label]:
                coverage[label][key] += 1
    return list(coverage.values())
