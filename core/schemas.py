"""
core/schemas.py
----------
1. Pydantic models = the "shape" the AI's JSON answer must have.
2. parse_json()    = turns the AI's text into a Python dict.
3. get_structured()= asks the AI, checks the answer, and if it is wrong it
                     sends the error back to the AI and tries again.
"""

import json
import re
from dataclasses import dataclass, field
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator

from core import llm_client


# ---------------------------------------------------------------------------
# 1. Pydantic models
# ---------------------------------------------------------------------------
class Sentiment(BaseModel):
    label: Literal["positive", "neutral", "negative"]
    confidence: float = Field(ge=0, le=1)          # a number from 0 to 1
    reasons: List[str] = Field(min_length=1)


class ReplySet(BaseModel):
    """WhatsApp Reply Assistant: sentiment of the incoming message + 3 replies."""
    incoming_sentiment: Sentiment
    replies: List[str] = Field(min_length=3, max_length=3)

    @field_validator("replies")
    @classmethod
    def replies_not_empty(cls, value):
        if any(not reply.strip() for reply in value):
            raise ValueError("a reply is empty")
        return value


class JsonDataset(BaseModel):
    """JSON Generator: a list of rows (each row is a dictionary)."""
    rows: List[dict] = Field(min_length=1)


class QuizQuestion(BaseModel):
    question: str = Field(min_length=5)
    options: List[str] = Field(min_length=4, max_length=4)   # exactly 4
    correct_index: int = Field(ge=0, le=3)                    # 0, 1, 2 or 3
    explanation: str = Field(min_length=3)

    @field_validator("options")
    @classmethod
    def options_must_differ(cls, value):
        if len(set(value)) != 4:
            raise ValueError("the 4 options must all be different")
        return value


class Quiz(BaseModel):
    questions: List[QuizQuestion] = Field(min_length=1)


class NotesSummary(BaseModel):
    """Messy notes -> clean JSON (Task 4)."""
    title: str
    summary: str
    action_items: List[str]


class StoryScene(BaseModel):
    title: str
    text: str


class Story(BaseModel):
    title: str
    character_description: str       # we reuse this in EVERY image prompt
    scenes: List[StoryScene] = Field(min_length=3, max_length=4)


class ImagePrompts(BaseModel):
    prompts: List[str] = Field(min_length=3, max_length=4)


class LineItem(BaseModel):
    description: str
    quantity: float
    unit_price: float
    amount: float


class Invoice(BaseModel):
    vendor: str
    invoice_number: str
    date: str
    currency: str
    line_items: List[LineItem] = Field(min_length=1)
    subtotal: float
    tax: float
    total: float

    @model_validator(mode="after")
    def check_the_maths(self):
        lines_sum = round(sum(item.amount for item in self.line_items), 2)
        if abs(lines_sum - self.subtotal) > 0.01:
            raise ValueError(f"line items add up to {lines_sum} but subtotal is {self.subtotal}")
        if abs(self.subtotal + self.tax - self.total) > 0.01:
            raise ValueError(f"subtotal + tax = {round(self.subtotal + self.tax, 2)} but total is {self.total}")
        return self


# ---------------------------------------------------------------------------
# 2. parse_json: text -> Python object (also removes ```json code fences)
# ---------------------------------------------------------------------------
def parse_json(text):
    text = text.strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)(?:```|$)", text, re.DOTALL)
    if fenced:
        text = fenced.group(1).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # Last try: cut from the first { or [ to the last } or ]
        starts = [i for i in (text.find("{"), text.find("[")) if i != -1]
        ends = [i for i in (text.rfind("}"), text.rfind("]")) if i != -1]
        if starts and ends and min(starts) < max(ends):
            return json.loads(text[min(starts): max(ends) + 1])
        raise


# ---------------------------------------------------------------------------
# 3. get_structured: ask -> validate -> (if wrong) send the error back -> retry
# ---------------------------------------------------------------------------
@dataclass
class StructuredResult:
    data: Optional[BaseModel] = None   # the validated Pydantic object (None if failed)
    success: bool = False
    attempts: int = 0                  # 1, 2 or 3
    raw_text: str = ""                 # the last text the AI sent
    errors: list = field(default_factory=list)   # one message per failed attempt
    input_tokens: int = 0
    output_tokens: int = 0
    latency: float = 0.0
    cost: float = 0.0
    provider: str = ""
    model: str = ""

    @property
    def error(self):
        return self.errors[-1] if self.errors else ""


def get_structured(model_class, messages, max_retries=3, provider="gemini",
                   chat_function=None, check=None, task="structured", json_mode=True, **params):
    """
    model_class : the Pydantic class the answer must match
    messages    : normal chat messages
    max_retries : the maximum number of attempts (default 3)
    chat_function : normally llm_client.chat. Pass a fake one to test with a forced bad output.
    check       : optional extra function(data) that raises ValueError if something is wrong
    """
    if chat_function is None:
        chat_function = llm_client.chat

    # Tell the AI exactly which JSON shape we want.
    schema = json.dumps(model_class.model_json_schema())
    rules = ("Reply with JSON only (no extra words, no code fences). "
             "The JSON must match this JSON schema:\n" + schema)
    messages = [dict(m) for m in messages]
    if messages and messages[0]["role"] == "system":
        messages[0]["content"] = messages[0]["content"] + "\n\n" + rules
    else:
        messages.insert(0, {"role": "system", "content": rules})

    result = StructuredResult(provider=provider)

    for attempt in range(1, max_retries + 1):
        reply = chat_function(provider, messages, json_mode=json_mode, task=task,
                              retries=attempt - 1, **params)
        result.attempts = attempt
        result.raw_text = reply.text
        result.input_tokens += reply.input_tokens
        result.output_tokens += reply.output_tokens
        result.latency += reply.latency
        result.cost += reply.cost
        result.model = reply.model

        try:
            data = model_class.model_validate(parse_json(reply.text))   # parse + validate
            if check is not None:
                check(data)                                              # extra rules
            result.data = data
            result.success = True
            return result
        except (json.JSONDecodeError, ValidationError, ValueError) as error:
            problem = str(error).replace("\n", " ")[:400]
            result.errors.append(problem)
            # Send the AI's wrong answer + the error back, and ask it to fix it.
            messages.append({"role": "assistant", "content": reply.text})
            messages.append({"role": "user", "content":
                             f"Your last reply was not valid. Problem: {problem}\n"
                             "Fix it and reply with the corrected JSON only."})

    return result   # success is still False
