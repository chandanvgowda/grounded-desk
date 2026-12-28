import time
from google import genai
from google.genai import types, errors
from src.config import GEMINI_API_KEY, LLM_MODEL

_client = genai.Client(api_key=GEMINI_API_KEY)

def generate(prompt: str, system: str | None = None, json_schema=None, temperature: float = 0.2) -> str:
    config = types.GenerateContentConfig(system_instruction=system, temperature=temperature)
    if json_schema is not None:
        config.response_mime_type = "application/json"
        config.response_schema = json_schema
    for attempt in range(2):
        try:
            resp = _client.models.generate_content(model=LLM_MODEL, contents=prompt, config=config)
            return resp.text or ""
        except errors.APIError as e:
            if getattr(e, "code", None) == 429 and attempt == 0:
                time.sleep(20)  # one retry on the free-tier rate limit
                continue
            raise
    return ""