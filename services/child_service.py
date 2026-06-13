from database.db import fetch_query, execute_query

def add_child(name, dob, gender, blood, category, guardian_id, locality_id):
    return execute_query(
        """INSERT INTO Child(name,dob,gender,blood_group,category,guardian_id,locality_id)
           VALUES(%s,%s,%s,%s,%s,%s,%s)""",
        (name, dob, gender, blood, category, guardian_id, locality_id))

def update_child(cid, **f):
    f = {k: v for k, v in f.items() if k in {
        "name", "dob", "gender", "blood_group", "category", "guardian_id", "locality_id"
    }}
    if not f:
        return
    keys = ",".join(f"{k}=%s" for k in f)
    execute_query(f"UPDATE Child SET {keys} WHERE child_id=%s", (*f.values(), cid))

def delete_child(cid):
    execute_query("DELETE FROM Vaccination_Record WHERE child_id=%s",(cid,))
    execute_query("DELETE FROM QR_Identity WHERE child_id=%s",(cid,))
    execute_query("DELETE FROM Child WHERE child_id=%s",(cid,))

def list_children(search=None):
    sql = """SELECT c.*, g.name AS guardian_name, g.contact AS guardian_contact,
                    l.name AS locality_name, l.region AS locality_region,
                    q.qr_code
             FROM Child c LEFT JOIN Guardian g ON c.guardian_id=g.guardian_id
             LEFT JOIN Locality l ON c.locality_id=l.locality_id"""
    sql += " LEFT JOIN QR_Identity q ON c.child_id=q.child_id"
    params = ()
    if search:
        sql += """ WHERE c.name LIKE %s OR g.name LIKE %s OR l.name LIKE %s
                   OR q.qr_code LIKE %s OR c.child_id=%s"""
        like = f"%{search}%"
        try: cid = int(search)
        except: cid = -1
        params = (like, like, like, like, cid)
    sql += " ORDER BY c.child_id DESC"
    return fetch_query(sql, params)

def get_child(cid):
    rows = fetch_query("""SELECT c.*, g.name guardian_name, g.contact guardian_contact,
                                 l.name locality_name, l.region locality_region, q.qr_code
                          FROM Child c
                          LEFT JOIN Guardian g ON c.guardian_id=g.guardian_id
                          LEFT JOIN Locality l ON c.locality_id=l.locality_id
                          LEFT JOIN QR_Identity q ON c.child_id=q.child_id
                          WHERE c.child_id=%s""", (cid,))
    return rows[0] if rows else None

def guardians(): return fetch_query("SELECT * FROM Guardian ORDER BY name")
def localities(): return fetch_query("SELECT * FROM Locality ORDER BY name")
def add_guardian(name, contact, type_): 
    return execute_query("INSERT INTO Guardian(name,contact,type) VALUES(%s,%s,%s)",(name,contact,type_))
def update_guardian(guardian_id, name, contact, type_):
    execute_query("UPDATE Guardian SET name=%s,contact=%s,type=%s WHERE guardian_id=%s",
                  (name, contact, type_, guardian_id))
def add_locality(name, region):
    return execute_query("INSERT INTO Locality(name,region) VALUES(%s,%s)",(name,region))
def update_locality(locality_id, name, region):
    execute_query("UPDATE Locality SET name=%s,region=%s WHERE locality_id=%s", (name, region, locality_id))
def delete_locality(locality_id):
    execute_query("DELETE FROM Locality WHERE locality_id=%s", (locality_id,))

def category_counts():
    return fetch_query("""SELECT COALESCE(category,'Unspecified') label, COUNT(*) total
                          FROM Child GROUP BY COALESCE(category,'Unspecified') ORDER BY total DESC""")

def locality_counts():
    return fetch_query("""SELECT COALESCE(l.name,'Unassigned') locality, COUNT(c.child_id) total
                          FROM Child c LEFT JOIN Locality l ON c.locality_id=l.locality_id
                          GROUP BY COALESCE(l.name,'Unassigned') ORDER BY total DESC""")
