from database.db import fetch_query, execute_query

ROLE_CHOICES = ("Parent", "ASHA", "Anganwadi", "Orphanage", "Admin", "Government")

def login(username, password):
    rows = fetch_query("SELECT * FROM User WHERE username=%s AND password=%s", (username, password))
    return rows[0] if rows else None

def register(username, password, role, name=None, contact=None, locality_id=None):
    if role not in ROLE_CHOICES:
        raise ValueError("Invalid role")

    # create linked record
    linked_id = None
    if role == "Parent":
        linked_id = execute_query("INSERT INTO Guardian(name,contact,type) VALUES(%s,%s,%s)",
                                  (name or username, contact, "Parent"))
    elif role in ("ASHA","Anganwadi","Orphanage"):
        linked_id = execute_query("INSERT INTO Health_Worker(name,contact,role,locality_id) VALUES(%s,%s,%s,%s)",
                                  (name or username, contact, role, locality_id))
    return execute_query("INSERT INTO User(username,password,role,linked_id) VALUES(%s,%s,%s,%s)",
                         (username, password, role, linked_id))

def list_users():
    return fetch_query("SELECT user_id, username, role, linked_id FROM User ORDER BY user_id DESC")

def delete_user(user_id):
    execute_query("DELETE FROM User WHERE user_id=%s", (user_id,))
