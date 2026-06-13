import os, qrcode
import config
from database.db import execute_query, fetch_query

def generate_qr(child_id):
    os.makedirs(config.QR_DIR, exist_ok=True)
    payload = f"PEBBLE|CHILD|{child_id}"
    path = os.path.join(config.QR_DIR, f"child_{child_id}.png")
    qrcode.make(payload).save(path)
    rows = fetch_query("SELECT * FROM QR_Identity WHERE child_id=%s",(child_id,))
    if rows:
        execute_query("UPDATE QR_Identity SET qr_code=%s WHERE child_id=%s",(path,child_id))
    else:
        execute_query("INSERT INTO QR_Identity(child_id,qr_code) VALUES(%s,%s)",(child_id,path))
    return path
