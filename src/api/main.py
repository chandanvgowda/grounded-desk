from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel

app = FastAPI(title="GroundedDesk API")

class SignupIn(BaseModel):
    email: str
    password: str

class LoginIn(BaseModel):
    email: str
    password: str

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
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.4)")

@app.post("/customer/login")
def customer_login(body: LoginIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.4)")

@app.post("/employee/login")
def employee_login(body: LoginIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.5)")

@app.post("/chat")
def chat(body: ChatIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 6 and 9)")

@app.post("/search")
def search(body: SearchIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.6)")

@app.get("/leads")
def leads():
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 7)")

@app.post("/admin/employees")
def create_employee(body: EmployeeIn):
    raise HTTPException(status_code=501, detail="Not implemented yet (Step 8.5)")

@app.post("/voice/ask")
def voice_ask(audio: UploadFile):
    raise HTTPException(status_code=501, detail="Not implemented yet (Part 10)")