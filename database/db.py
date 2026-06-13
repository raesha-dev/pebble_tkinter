"""MySQL connection helpers and Pebble schema bootstrap."""
from pathlib import Path

import mysql.connector

import config

_conn = None

def connect_db():
    global _conn
    if _conn and _conn.is_connected():
        return _conn
    _conn = mysql.connector.connect(
        host=config.HOST, port=config.PORT,
        user=config.USERNAME, password=config.PASSWORD,
        database=config.DATABASE, autocommit=True,
    )
    return _conn

def close_db():
    global _conn
    if _conn and _conn.is_connected():
        _conn.close()
    _conn = None

def execute_query(sql, params=None):
    cur = connect_db().cursor()
    cur.execute(sql, params or ())
    last_id = cur.lastrowid
    cur.close()
    return last_id

def fetch_query(sql, params=None, dictionary=True):
    cur = connect_db().cursor(dictionary=dictionary)
    cur.execute(sql, params or ())
    rows = cur.fetchall()
    cur.close()
    return rows


# ---- Bootstrap schema (idempotent) ----
SCHEMA_SQL = [
"""CREATE TABLE IF NOT EXISTS Locality(
  locality_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  region VARCHAR(120)
)""",
"""CREATE TABLE IF NOT EXISTS Guardian(
  guardian_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  contact VARCHAR(40),
  type VARCHAR(40)
)""",
"""CREATE TABLE IF NOT EXISTS Health_Worker(
  worker_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  contact VARCHAR(40),
  role VARCHAR(40),
  locality_id INT,
  FOREIGN KEY(locality_id) REFERENCES Locality(locality_id) ON DELETE SET NULL
)""",
"""CREATE TABLE IF NOT EXISTS User(
  user_id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(60) UNIQUE NOT NULL,
  password VARCHAR(255) NOT NULL,
  role VARCHAR(30) NOT NULL,
  linked_id INT
)""",
"""CREATE TABLE IF NOT EXISTS Child(
  child_id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  dob DATE NOT NULL,
  gender VARCHAR(10),
  blood_group VARCHAR(8),
  category VARCHAR(30),
  guardian_id INT,
  locality_id INT,
  FOREIGN KEY(guardian_id) REFERENCES Guardian(guardian_id) ON DELETE SET NULL,
  FOREIGN KEY(locality_id) REFERENCES Locality(locality_id) ON DELETE SET NULL
)""",
"""CREATE TABLE IF NOT EXISTS Vaccine(
  vaccine_id INT AUTO_INCREMENT PRIMARY KEY,
  vaccine_name VARCHAR(80) NOT NULL,
  recommended_age INT NOT NULL COMMENT 'days from birth'
)""",
"""CREATE TABLE IF NOT EXISTS Vaccination_Record(
  record_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  vaccine_id INT NOT NULL,
  date_given DATE,
  status VARCHAR(20) DEFAULT 'Pending',
  proof_image VARCHAR(255),
  notes TEXT,
  FOREIGN KEY(child_id) REFERENCES Child(child_id) ON DELETE CASCADE,
  FOREIGN KEY(vaccine_id) REFERENCES Vaccine(vaccine_id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS QR_Identity(
  qr_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  qr_code VARCHAR(255),
  FOREIGN KEY(child_id) REFERENCES Child(child_id) ON DELETE CASCADE
)""",
"""CREATE TABLE IF NOT EXISTS AI_Insights(
  insight_id INT AUTO_INCREMENT PRIMARY KEY,
  child_id INT NOT NULL,
  risk_level VARCHAR(20),
  prediction TEXT,
  FOREIGN KEY(child_id) REFERENCES Child(child_id) ON DELETE CASCADE
)""",
]

DEFAULT_VACCINES = [
    ("BCG", 0), ("OPV-0", 0), ("Hepatitis B-1", 0),
    ("Pentavalent-1", 42), ("Rotavirus-1", 42), ("PCV-1", 42), ("IPV-1", 42),
    ("Pentavalent-2", 70), ("Rotavirus-2", 70), ("PCV-2", 70),
    ("Pentavalent-3", 98), ("Rotavirus-3", 98), ("IPV-2", 98),
    ("MMR-1", 270), ("Hepatitis B-3", 180),
]

def init_schema():
    for path in (config.UPLOAD_DIR, config.QR_DIR, config.REPORT_DIR, config.ASSETS_DIR):
        Path(path).mkdir(parents=True, exist_ok=True)

    # ensure database exists
    tmp = mysql.connector.connect(host=config.HOST, port=config.PORT,
                                  user=config.USERNAME, password=config.PASSWORD)
    c = tmp.cursor()
    c.execute(f"CREATE DATABASE IF NOT EXISTS {config.DATABASE}")
    c.close(); tmp.close()

    for stmt in SCHEMA_SQL:
        execute_query(stmt)

    # seed vaccines if empty
    rows = fetch_query("SELECT COUNT(*) AS c FROM Vaccine")
    if rows and rows[0]["c"] == 0:
        for name, age in DEFAULT_VACCINES:
            execute_query("INSERT INTO Vaccine(vaccine_name, recommended_age) VALUES(%s,%s)", (name, age))

    # seed default admin
    rows = fetch_query("SELECT COUNT(*) AS c FROM User WHERE role='Admin'")
    if rows and rows[0]["c"] == 0:
        execute_query("INSERT INTO User(username,password,role) VALUES(%s,%s,%s)",
                      ("admin", "admin123", "Admin"))

    rows = fetch_query("SELECT COUNT(*) AS c FROM User WHERE role='Government'")
    if rows and rows[0]["c"] == 0:
        execute_query("INSERT INTO User(username,password,role) VALUES(%s,%s,%s)",
                      ("government", "gov123", "Government"))

    # seed a locality
    rows = fetch_query("SELECT COUNT(*) AS c FROM Locality")
    if rows and rows[0]["c"] == 0:
        for name, region in (("Ward 12", "Sector 5"), ("Ward 11", "Sector 4"), ("Ward 13", "Sector 6")):
            execute_query("INSERT INTO Locality(name,region) VALUES(%s,%s)", (name, region))

    rows = fetch_query("SELECT COUNT(*) AS c FROM Health_Worker")
    if rows and rows[0]["c"] == 0:
        ward = fetch_query("SELECT locality_id FROM Locality ORDER BY locality_id LIMIT 1")[0]["locality_id"]
        execute_query(
            "INSERT INTO Health_Worker(name,contact,role,locality_id) VALUES(%s,%s,%s,%s)",
            ("Sunita Devi", "9000000000", "ASHA", ward),
        )
