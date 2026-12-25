import os
from dotenv import load_dotenv

load_dotenv()

def _int(name, default):
    return int(os.getenv(name, default))

APP_ENV = os.getenv("APP_ENV", "production")
SUPABASE_URL = os.environ["SUPABASE_URL"]
SUPABASE_SERVICE_KEY = os.environ["SUPABASE_SERVICE_KEY"]
JWT_SECRET_CUSTOMER = os.environ["JWT_SECRET_CUSTOMER"]
JWT_SECRET_EMPLOYEE = os.environ["JWT_SECRET_EMPLOYEE"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]
LLM_MODEL = os.getenv("LLM_MODEL", "gemini-2.5-flash")
EMAIL_API_KEY = os.getenv("EMAIL_API_KEY", "")
EMAIL_FROM = os.getenv("EMAIL_FROM", "onboarding@resend.dev")
SALES_NOTIFY_EMAIL = os.getenv("SALES_NOTIFY_EMAIL", "")
ALLOWED_ORIGINS = [o.strip() for o in os.getenv("ALLOWED_ORIGINS", "").split(",") if o.strip()]
CUSTOMER_TOKEN_MINUTES = _int("CUSTOMER_TOKEN_MINUTES", 60)
EMPLOYEE_TOKEN_MINUTES = _int("EMPLOYEE_TOKEN_MINUTES", 30)
LEAD_QUANTITY_THRESHOLD = _int("LEAD_QUANTITY_THRESHOLD", 500)
RAG_MIN_SCORE = float(os.getenv("RAG_MIN_SCORE", "0.35"))
TOP_K = 5
MAX_MESSAGE_CHARS = 2000
FALLBACK = "I don't have that information. I can connect you with our team."