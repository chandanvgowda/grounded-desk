import httpx
from src.config import EMAIL_API_KEY, EMAIL_FROM

def send_email(to: str, subject: str, body: str) -> bool:
    if not EMAIL_API_KEY:
        return False
    r = httpx.post(
        "https://api.resend.com/emails",
        headers={"Authorization": f"Bearer {EMAIL_API_KEY}"},
        json={"from": EMAIL_FROM, "to": [to], "subject": subject, "text": body},
        timeout=10,
    )
    return r.status_code < 300