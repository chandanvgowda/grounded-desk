import datetime as dt
import jwt
import pyotp
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from src.config import JWT_SECRET_EMPLOYEE, EMPLOYEE_TOKEN_MINUTES
from src.util import now_utc

ph = PasswordHasher()

ROLE_TAGS = {
    "sales": ["public", "sales"],
    "support": ["public", "support"],
    "admin": ["public", "sales", "support", "admin"],
}
CUSTOMER_TAGS = ["public"]

def tags_for_employee(role: str) -> list[str]:
    return ROLE_TAGS.get(role, [])

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(password_hash: str, password: str) -> bool:
    try:
        return ph.verify(password_hash, password)
    except VerifyMismatchError:
        return False

def new_totp_secret() -> str:
    return pyotp.random_base32()

def totp_uri(email: str, secret: str) -> str:
    return pyotp.TOTP(secret).provisioning_uri(name=email, issuer_name="GroundedDesk")

def check_totp(secret: str, code: str) -> bool:
    return pyotp.TOTP(secret).verify(code, valid_window=1)

def make_employee_token(employee_id: str, role: str) -> str:
    exp = now_utc() + dt.timedelta(minutes=EMPLOYEE_TOKEN_MINUTES)
    return jwt.encode({"sub": employee_id, "aud": "employee", "role": role, "exp": exp},
                      JWT_SECRET_EMPLOYEE, algorithm="HS256")

def decode_employee_token(token: str) -> dict:
    return jwt.decode(token, JWT_SECRET_EMPLOYEE, algorithms=["HS256"], audience="employee")