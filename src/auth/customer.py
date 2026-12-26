import datetime as dt
import secrets
import jwt
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from src.config import JWT_SECRET_CUSTOMER, CUSTOMER_TOKEN_MINUTES
from src.notify import send_email
from src.util import now_utc

ph = PasswordHasher()

# Temporary: codes are held in memory. They reset when the server restarts.
_pending_codes: dict[str, tuple[str, dt.datetime]] = {}
_reset_codes: dict[str, tuple[str, dt.datetime]] = {}

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(password_hash: str, password: str) -> bool:
    try:
        return ph.verify(password_hash, password)
    except VerifyMismatchError:
        return False

def make_token(customer_id: str) -> str:
    exp = now_utc() + dt.timedelta(minutes=CUSTOMER_TOKEN_MINUTES)
    return jwt.encode({"sub": customer_id, "aud": "customer", "exp": exp},
                      JWT_SECRET_CUSTOMER, algorithm="HS256")

def decode_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET_CUSTOMER, algorithms=["HS256"], audience="customer")

def start_verification(email: str) -> None:
    code = f"{secrets.randbelow(10**6):06d}"
    _pending_codes[email] = (code, now_utc() + dt.timedelta(minutes=10))
    sent = send_email(email, "Your GroundedDesk code",
                      f"Your verification code is {code}. It expires in 10 minutes.")
    if not sent:
        print(f"[dev] verification code for {email}: {code}")

def check_code(email: str, code: str) -> bool:
    entry = _pending_codes.get(email)
    if not entry:
        return False
    stored, expires = entry
    if now_utc() > expires or not secrets.compare_digest(stored, code):
        return False
    del _pending_codes[email]
    return True

def start_password_reset(email: str) -> None:
    code = f"{secrets.randbelow(10**6):06d}"
    _reset_codes[email] = (code, now_utc() + dt.timedelta(minutes=10))
    sent = send_email(email, "Your GroundedDesk password reset code",
                      f"Your password reset code is {code}. It expires in 10 minutes.")
    if not sent:
        print(f"[dev] password reset code for {email}: {code}")

def check_reset_code(email: str, code: str) -> bool:
    entry = _reset_codes.get(email)
    if not entry:
        return False
    stored, expires = entry
    if now_utc() > expires or not secrets.compare_digest(stored, code):
        return False
    del _reset_codes[email]
    return True