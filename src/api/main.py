import datetime as dt
from fastapi import FastAPI, HTTPException, UploadFile, Header
from pydantic import BaseModel
from src.auth.customer import (
    hash_password, verify_password, make_token, decode_token,
    start_verification, check_code, start_password_reset, check_reset_code,
)
from src.auth.employee import (
    hash_password as emp_hash, verify_password as emp_verify,
    new_totp_secret, totp_uri, check_totp, make_employee_token,
    decode_employee_token, tags_for_employee, CUSTOMER_TAGS,
)
from src.db.client import db
from src.rag.retrieve import search_documents
from src.rag.answer import grounded_answer
from src.rag.lead import extract_lead
from src.rag.leads_flow import handle_lead
from src.memory.conversation import (
    get_or_create_conversation, recent_messages, save_message, maybe_summarize,
)
from src.util import now_utc, iso, parse_ts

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

class EmployeeLoginIn(BaseModel):
    email: str
    password: str
    totp_code: str

class EmployeeIn(BaseModel):
    email: str
    password: str
    department: str
    role: str

class ChatIn(BaseModel):
    message: str
    conversation_id: str | None = None

class SearchIn(BaseModel):
    question: str

def _bearer(authorization: str | None) -> str:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing token")
    return authorization.removeprefix("Bearer ")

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
    rows = db().table("customers") \
        .select("id,password_hash,email_verified,failed_attempts,locked_until") \
        .eq("email", email).execute().data
    if not rows:
        raise HTTPException(status_code=401, detail="Invalid email or password")
    acct = rows[0]

    locked_until = acct.get("locked_until")
    if locked_until and parse_ts(locked_until) > now_utc():
        raise HTTPException(status_code=423, detail="Account locked. Try again in 15 minutes.")

    if not verify_password(acct["password_hash"], body.password):
        attempts = (acct.get("failed_attempts") or 0) + 1
        update = {"failed_attempts": attempts}
        if attempts >= 5:
            update["locked_until"] = iso(now_utc() + dt.timedelta(minutes=15))
            update["failed_attempts"] = 0
        db().table("customers").update(update).eq("id", acct["id"]).execute()
        raise HTTPException(status_code=401, detail="Invalid email or password")

    if not acct["email_verified"]:
        raise HTTPException(status_code=403, detail="Email not verified")

    db().table("customers").update({"failed_attempts": 0, "locked_until": None}) \
        .eq("id", acct["id"]).execute()
    return {"token": make_token(acct["id"]), "token_type": "bearer"}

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
def chat(body: ChatIn, authorization: str | None = Header(default=None)):
    token = _bearer(authorization)
    try:
        claims = decode_token(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    owner_id = claims["sub"]
    if len(body.message) > 2000:
        raise HTTPException(status_code=400, detail="Message too long")

    try:
        conv_id = get_or_create_conversation(owner_id, body.conversation_id)
    except LookupError:
        raise HTTPException(status_code=404, detail="Conversation not found")

    history = recent_messages(owner_id, conv_id)
    save_message(conv_id, "user", body.message)

    fields = extract_lead(body.message)
    if fields is None:
        reply = "Could you tell me the product, quantity, and delivery city?"
        sources = []
    else:
        lead = handle_lead(fields, conversation_id=conv_id)
        if lead.get("hot"):
            reply = ("Thanks. Your request has been passed to our sales team, "
                     "and a draft quote will be reviewed by a person before it is sent.")
            save_message(conv_id, "assistant", reply)
            maybe_summarize(owner_id, conv_id)
            return {"conversation_id": conv_id, "reply": reply,
                    "lead_id": lead["lead_id"], "quote": lead["quote"]}
        memory = "\n".join(f"{m['role']}: {m['content']}" for m in history)
        result = grounded_answer(body.message, CUSTOMER_TAGS, memory=memory)
        reply, sources = result["answer"], result["sources"]

    save_message(conv_id, "assistant", reply)
    maybe_summarize(owner_id, conv_id)
    return {"conversation_id": conv_id, "reply": reply, "sources": sources}

@app.post("/admin/employees")
def create_employee(body: EmployeeIn, authorization: str | None = Header(default=None)):
    try:
        claims = decode_employee_token(_bearer(authorization))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if claims.get("role") != "admin":
        raise HTTPException(status_code=403, detail="Admin role required")
    if body.role not in ("sales", "support", "admin"):
        raise HTTPException(status_code=400, detail="Invalid role")
    secret = new_totp_secret()
    db().table("employees").insert({
        "email": body.email.lower().strip(),
        "password_hash": emp_hash(body.password),
        "department": body.department,
        "role": body.role,
        "totp_secret": secret,
    }).execute()
    return {"status": "employee created", "totp_uri": totp_uri(body.email, secret)}

@app.post("/employee/login")
def employee_login(body: EmployeeLoginIn):
    email = body.email.lower().strip()
    rows = db().table("employees") \
        .select("id,password_hash,role,totp_secret,active") \
        .eq("email", email).execute().data
    if not rows or not rows[0]["active"]:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    emp = rows[0]
    if not emp_verify(emp["password_hash"], body.password):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if not check_totp(emp["totp_secret"], body.totp_code):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    return {"token": make_employee_token(emp["id"], emp["role"]), "token_type": "bearer"}

@app.post("/search")
def search(body: SearchIn, authorization: str | None = Header(default=None)):
    try:
        claims = decode_employee_token(_bearer(authorization))
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    tags = tags_for_employee(claims.get("role", ""))
    if not tags:
        raise HTTPException(status_code=403, detail="No document access for this role")
    results = search_documents(body.question, tags)
    return {"results": [{"source": r["source"], "text": r["chunk_text"]} for r in results]}

@app.get("/leads")
def leads():
    raise HTTPException(status_code=501, detail="Not implemented yet (employee lead queue)")

@app.post("/voice/ask")
def voice_ask(audio: UploadFile):
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 10)")