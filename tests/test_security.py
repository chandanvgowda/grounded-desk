import datetime as dt
import jwt
import pytest
from fastapi.testclient import TestClient
from src.api.main import app
from src.auth.customer import make_token
from src.config import JWT_SECRET_EMPLOYEE
from src.util import now_utc

client = TestClient(app)

def test_customer_token_cannot_search():
    # Customer tokens have aud "customer", so the employee check must reject them.
    token = make_token("00000000-0000-0000-0000-000000000001")
    r = client.post("/search", json={"question": "payment terms"},
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code in (401, 403)

def test_expired_token_returns_401():
    exp = now_utc() - dt.timedelta(minutes=1)
    token = jwt.encode({"sub": "x", "aud": "employee", "role": "admin", "exp": exp},
                       JWT_SECRET_EMPLOYEE, algorithm="HS256")
    r = client.post("/search", json={"question": "payment terms"},
                    headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401

def test_customer_cannot_get_admin_chunks(monkeypatch):
    # Confirm the search only ever receives the role's tags, never admin tags for a non-admin.
    import src.api.main as main
    seen = {}
    def fake_search(question, tags):
        seen["tags"] = tags
        return []
    monkeypatch.setattr(main, "search_documents", fake_search)
    token = jwt.encode({"sub": "x", "aud": "employee", "role": "sales",
                        "exp": now_utc() + dt.timedelta(minutes=5)},
                       JWT_SECRET_EMPLOYEE, algorithm="HS256")
    client.post("/search", json={"question": "refund approval"},
                headers={"Authorization": f"Bearer {token}"})
    assert "admin" not in seen["tags"]
    assert "support" not in seen["tags"]

def test_body_allowed_tags_is_ignored(monkeypatch):
    import src.api.main as main
    seen = {}
    def fake_search(question, tags):
        seen["tags"] = tags
        return []
    monkeypatch.setattr(main, "search_documents", fake_search)
    token = jwt.encode({"sub": "x", "aud": "employee", "role": "sales",
                        "exp": now_utc() + dt.timedelta(minutes=5)},
                       JWT_SECRET_EMPLOYEE, algorithm="HS256")
    client.post("/search", json={"question": "x", "allowed_tags": ["admin"]},
                headers={"Authorization": f"Bearer {token}"})
    assert "admin" not in seen["tags"]

def test_wrong_password_lockout(monkeypatch):
    # Lockout uses the customers table; this test needs a real test account.
    # Covered by the manual lockout test in Step 8.4, so skip here.
    pytest.skip("Lockout is tested manually against a real account (Step 8.4).")