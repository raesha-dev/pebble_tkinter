from datetime import date, datetime, timedelta

def parse_date(s):
    if isinstance(s, (date, datetime)): return s if isinstance(s,date) else s.date()
    for fmt in ("%Y-%m-%d","%d-%m-%Y","%d/%m/%Y"):
        try: return datetime.strptime(s, fmt).date()
        except Exception: pass
    raise ValueError(f"Bad date: {s}")

def age_string(dob):
    dob = parse_date(dob)
    today = date.today()
    days = (today - dob).days
    months = days // 30
    rem = days - months * 30
    return f"{months}M {rem}D"

def due_date(dob, days_offset):
    return parse_date(dob) + timedelta(days=int(days_offset))
