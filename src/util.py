import datetime as dt

def now_utc():
    return dt.datetime.now(dt.timezone.utc)

def iso(d):
    return d.isoformat()

def parse_ts(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00"))