from database.db import execute_query, fetch_query


def list_health_workers():
    return fetch_query("""SELECT h.*, l.name locality_name
                          FROM Health_Worker h
                          LEFT JOIN Locality l ON h.locality_id=l.locality_id
                          ORDER BY h.worker_id DESC""")


def save_health_worker(name, contact, role, locality_id=None, worker_id=None):
    if worker_id:
        execute_query("""UPDATE Health_Worker
                         SET name=%s,contact=%s,role=%s,locality_id=%s WHERE worker_id=%s""",
                      (name, contact, role, locality_id, worker_id))
        return worker_id
    return execute_query("""INSERT INTO Health_Worker(name,contact,role,locality_id)
                            VALUES(%s,%s,%s,%s)""", (name, contact, role, locality_id))


def delete_health_worker(worker_id):
    execute_query("DELETE FROM Health_Worker WHERE worker_id=%s", (worker_id,))


def add_user(username, password, role, linked_id=None):
    return execute_query("""INSERT INTO User(username,password,role,linked_id)
                            VALUES(%s,%s,%s,%s)""", (username, password, role, linked_id))
