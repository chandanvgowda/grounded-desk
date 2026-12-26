import getpass
import qrcode
from src.auth.employee import hash_password, new_totp_secret, totp_uri
from src.db.client import db

def main():
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password (16+ characters, hidden): ")
    if len(password) < 16:
        raise SystemExit("Password must be at least 16 characters.")

    secret = new_totp_secret()
    db().table("employees").insert({
        "email": email,
        "password_hash": hash_password(password),
        "department": "management",
        "role": "admin",
        "totp_secret": secret,
    }).execute()

    qrcode.make(totp_uri(email, secret)).save("admin_qr.png")
    print("Admin created. QR code saved to admin_qr.png in the project folder.")
    print("Scan it in your authenticator app, then delete admin_qr.png.")

if __name__ == "__main__":
    main()