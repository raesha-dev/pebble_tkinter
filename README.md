# Pebble

Localized Child Healthcare Intelligence & Vaccination Tracking System

Pebble is a Python 3.12+ Tkinter desktop application with a MySQL backend. It is built for government healthcare staff, ASHA workers, Anganwadi workers, orphanages, and parents. The UI uses a clean light blue, white, green, and black healthcare palette.

## Features

- MySQL schema bootstrap with the required Pebble tables.
- Login and registration for Parent, ASHA, Anganwadi, Orphanage, Admin, and Government roles.
- Role-based dashboard navigation.
- Child add/edit/view, guardian and locality assignment, instant search.
- Vaccination schedule engine with upcoming, pending, missed, and given statuses.
- Vaccination record add/update/delete with proof image upload.
- Vaccine master add/edit/delete.
- QR generation, view, save, and print handoff for every child.
- CSV and PDF reports for children, vaccinations, locality coverage, and child vaccination cards.
- Government statistics, coverage by locality, trends, and risk indicators.
- AI insights prototype with risk level and prediction notes.
- Optional Flask backend API over the same services.

## Project Structure

```text
pebble/
├── main.py
├── api.py
├── config.py
├── database/
│   ├── db.py
│   └── schema.sql
├── models/
├── services/
├── views/
├── controllers/
├── reports/
├── assets/
├── uploads/
├── qr/
└── utils/
```

## MySQL Configuration

Edit `config.py` before running:

```python
HOST = "localhost"
PORT = 3306
USERNAME = "root"
PASSWORD = "MysqlRoot@12345"
DATABASE = "pebble_db"
```

The app automatically creates the database, tables, seed vaccines, starter localities, and default users on first launch. You can also inspect or run the schema manually from `database/schema.sql`.

## Install

Use a Python build with Tkinter support. On this machine, the framework Python 3.12 path is:

```bash
/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12
```

Recommended setup:

```bash
cd "/Users/reesha/Library/Mobile Documents/com~apple~CloudDocs/CODE SPACES/pbl_pebble_verse_tkinter_dbms/pebble"

/Library/Frameworks/Python.framework/Versions/3.12/bin/python3.12 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Run Desktop App

Make sure MySQL is running, then:

```bash
cd "/Users/reesha/Library/Mobile Documents/com~apple~CloudDocs/CODE SPACES/pbl_pebble_verse_tkinter_dbms/pebble"
source .venv/bin/activate
python main.py
```

Default accounts:

```text
Admin:      admin / admin123
Government: government / gov123
```

Use Register on the login screen for Parent, ASHA, Anganwadi, and Orphanage users.

## Optional Flask Backend

The Tkinter app does not require Flask to run. To start the optional API:

```bash
cd "/Users/reesha/Library/Mobile Documents/com~apple~CloudDocs/CODE SPACES/pbl_pebble_verse_tkinter_dbms/pebble"
source .venv/bin/activate
python api.py
```

Endpoints:

```text
GET  http://127.0.0.1:5000/health
GET  http://127.0.0.1:5000/children
POST http://127.0.0.1:5000/children
GET  http://127.0.0.1:5000/vaccines
GET  http://127.0.0.1:5000/stats
```

## Verification

Local syntax verification was run with:

```bash
python3 -m py_compile main.py api.py config.py database/db.py services/*.py views/*.py utils/*.py models/*.py controllers/*.py
```

The system `python3` on this Mac is Python 3.14 without `_tkinter`, so use Python 3.12 or another Tk-enabled Python for the GUI.
