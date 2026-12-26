from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel
from src.auth.customer import (
    hash_password, verify_password, make_token, start_verification,
    check_code, start_password_reset, check_reset_code,
)
from src.db.client import db

app = FastAPI(title="GroundedDesk API")

class SignupIn(BaseModel):
    email: str
    password: str

class LoginIn(BaseModel):
    email: str
    password: str

class VerifyIn(BaseModel):
    email: str
    code: str

class ForgotIn(BaseModel):
    email: str

class ResetIn(BaseModel):
    email: str
    code: str
    new_password: str

class ChatIn(BaseModel):
    message: str

class SearchIn(BaseModel):
    question: str

class EmployeeIn(BaseModel):
    email: str
    department: str
    role: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/customer/signup")
def customer_signup(body: SignupIn):
    if len(body.password) < 10:
        raise HTTPException(status_code=400, detail="Password must be at least 10 characters")
    email = body.email.lower().strip()
    existing = db().table("customers").select("id").eq("email", email).execute().data
    if existing:
        raise HTTPException(status_code=409, detail="Account already exists")
    db().table("customers").insert({
        "email": email,
        "password_hash": hash_password(body.password),
    }).execute()
    start_verification(email)
    return {"status": "verification code sent"}

@app.post("/customer/verify-email")
def customer_verify(body: VerifyIn):
    email = body.email.lower().strip()
    if not check_code(email, body.code):
        raise HTTPException(status_code=400, detail="Invalid or expired code")
    db().table("customers").update({"email_verified": True}).eq("email", email).execute()
    return {"status": "verified"}

@app.post("/customer/login")
def customer_login(body: LoginIn):
    email = body.email.lower().strip()
    rows = db().table("customers").select("id,password_hash,email_verified") \
        .eq("email", email).execute().data
    if not rows or not verify_password(rows[0]["password_hash"], body.password):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    if not rows[0]["email_verified"]:
        raise HTTPException(status_code=403, detail="Email not verified")
    return {"token": make_token(rows[0]["id"]), "token_type": "bearer"}

@app.post("/customer/forgot-password")
def customer_forgot_password(body: ForgotIn):
    email = body.email.lower().strip()
    rows = db().table("customers").select("id").eq("email", email).execute().data
    # Same message whether or not the email exists, so it doesn't reveal accounts.
    if rows:
        start_password_reset(email)
    return {"status": "if the account exists, a reset code was sent"}

@app.post("/customer/reset-password")
def customer_reset_password(body: ResetIn):
    if len(body.new_password) < 10:
        raise HTTPException(status_code=400, detail="Password must be at least 10 characters")
    email = body.email.lower().strip()
    if not check_reset_code(email, body.code):
        raise HTTPException(status_code=400, detail="Invalid or expired code")
    db().table("customers").update({"password_hash": hash_password(body.new_password)}) \
        .eq("email", email).execute()
    return {"status": "password updated"}

@app.post("/chat")
def chat(body: ChatIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 6 and 9)")

@app.post("/search")
def search(body: SearchIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.6)")

@app.get("/leads")
def leads():
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 7)")

@app.post("/employee/login")
def employee_login(body: LoginIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.5)")

@app.post("/admin/employees")
def create_employee(body: EmployeeIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.5)")

@app.post("/voice/ask")
def voice_ask(audio: UploadFile):
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 10)")