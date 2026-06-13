"""Database & app configuration for Pebble."""

# ---- MySQL Connection ----
HOST = "localhost"
PORT = 3306
USERNAME = "root"
PASSWORD = "MysqlRoot@12345"
DATABASE = "pebble_db"

# ---- Paths ----
UPLOAD_DIR = "uploads"
QR_DIR = "qr"
REPORT_DIR = "reports/out"
ASSETS_DIR = "assets"

# ---- UI Theme ----
APP_NAME = "Pebble"
APP_TAGLINE = "A Stepping Stone to Healthier Childhoods"
COLOR_PRIMARY = "#1E5FBF"   # blue
COLOR_ACCENT  = "#22A06B"   # green
COLOR_BG      = "#F4F8FD"   # light blue-white
COLOR_CARD    = "#FFFFFF"
COLOR_TEXT    = "#0A0A0A"
COLOR_MUTED   = "#6B7280"
