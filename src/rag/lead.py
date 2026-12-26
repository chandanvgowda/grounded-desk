import json
from pydantic import BaseModel, ValidationError
from src.rag.llm import generate
from src.rag.prompt_loader import load

class LeadFields(BaseModel):
    product_code: str | None = None
    quantity: int | None = None
    delivery_city: str | None = None
    deadline: str | None = None
    notes: str | None = None

def extract_lead(message: str) -> LeadFields | None:
    # First attempt, then one retry with the validation error, per the guide.
    prompt = f"Customer message:\n{message}"
    for attempt in range(2):
        raw = generate(prompt, system=load("lead_extraction"), temperature=0.0)
        try:
            return LeadFields(**json.loads(raw.strip().removeprefix("```json").removesuffix("```")))
        except (json.JSONDecodeError, ValidationError) as e:
            prompt = f"{prompt}\n\nYour last reply was invalid: {e}. Return corrected JSON only."
    return None  # caller asks the customer a clarifying question