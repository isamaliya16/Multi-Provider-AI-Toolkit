"""
Offline tests - they use the mock provider, so no keys or internet are needed.
Run:  python tests/test_offline.py
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ["MOCK_BAD_FIRST"] = "0"

import tempfile
from core import llm_client as _lc
_lc.LOG_FILE = os.path.join(tempfile.mkdtemp(), 'calls_log.csv')   # tests must not touch your real log
import tools
from core import llm_client
from core.llm_client import LLMResult
from core.schemas import Invoice, NotesSummary, get_structured, parse_json

passed = 0


def check(name, condition):
    global passed
    print(("PASS  " if condition else "FAIL  ") + name)
    assert condition, name
    passed += 1


# 1. parse_json removes code fences and chatter
check("parse_json with fences", parse_json('Here:\n```json\n{"a": 1}\n```') == {"a": 1})
check("parse_json plain", parse_json('{"a": 2}') == {"a": 2})

# 2. Invoice maths validator
good = {"vendor": "A", "invoice_number": "1", "date": "2026-01-01", "currency": "INR",
        "line_items": [{"description": "x", "quantity": 1, "unit_price": 10, "amount": 10}],
        "subtotal": 10, "tax": 1, "total": 11}
Invoice.model_validate(good)
bad = dict(good, total=15)
try:
    Invoice.model_validate(bad)
    check("invoice validator rejects wrong total", False)
except ValueError:
    check("invoice validator rejects wrong total", True)

# 3. Forced bad output: attempt 1 broken, attempt 2 fixed
answers = ['{"title": "T", "summary": ', json.dumps({"title": "T", "summary": "S", "action_items": ["a"]})]
calls = {"n": 0}


def fake_chat(provider, messages, **kwargs):
    text = answers[calls["n"]]
    calls["n"] += 1
    return LLMResult(text=text, provider="fake", model="fake", input_tokens=10, output_tokens=5)


result = get_structured(NotesSummary, [{"role": "user", "content": "notes"}], chat_function=fake_chat)
check("retry loop fixes a broken answer", result.success and result.attempts == 2)

# 4. Always-bad output ends as a failure after 3 attempts
def always_bad(provider, messages, **kwargs):
    return LLMResult(text="not json", provider="fake", model="fake")


result = get_structured(NotesSummary, [{"role": "user", "content": "x"}], chat_function=always_bad)
check("3 bad answers -> failure", (not result.success) and result.attempts == 3)

# 5. The five tools with the mock provider
r = tools.reply_assistant("mock", "Hello!")
check("reply assistant gives 3 replies", r.success and len(r.data.replies) == 3)
r = tools.json_generator("mock", "students", 7)
check("json generator gives 7 rows", r.success and len(r.data.rows) == 7)
notes = open(os.path.join(os.path.dirname(__file__), "..", "data", "notes_sample.txt"), encoding="utf-8").read()
r = tools.quiz_maker("mock", notes, 5)
check("quiz maker gives 5 valid questions", r.success and len(r.data.questions) == 5)

folder = tempfile.mkdtemp()
steps = []
chain = tools.run_story_chain("mock", "a robot", "cartoon", folder, update=lambda s, st, m: steps.append((s, st)), wait=0.01)
check("story chain makes 3 images + storybook", len(chain["images"]) == 3 and os.path.exists(chain["storybook"]))

# 6. Chain failure handling: image 2 always fails -> placeholder + log + resume
folder2 = tempfile.mkdtemp()


def flaky_images(prompt, number):
    if number == 1:
        raise RuntimeError("image service down")
    return tools.mock_image(prompt, number)


chain = tools.run_story_chain("mock", "a dog", "comic book", folder2, wait=0.01, image_function=flaky_images)
statuses = [i["status"] for i in chain["images"]]
check("failed image becomes placeholder", statuses == ["ok", "placeholder", "ok"])
check("failure is logged", os.path.exists(os.path.join(folder2, "chain_errors.log")))
chain = tools.run_story_chain("mock", "a dog", "comic book", folder2, wait=0.01)   # resume, image service back
check("resume repairs the placeholder", [i["status"] for i in chain["images"]] == ["ok", "ok", "ok"])

# 7. Invoice extractor + accuracy
from samples.make_sample_data import FAKE_INVOICES
image = open(os.path.join(os.path.dirname(__file__), "..", "data", "invoices", "invoice_1.png"), "rb").read()
r = tools.extract_invoice("mock", image)
accuracy, details = tools.compare_invoice(r.data.model_dump(), FAKE_INVOICES[0]["truth"])
check("invoice 1 extracted with 100% accuracy (mock)", r.success and accuracy == 1.0)
accuracy2, _ = tools.compare_invoice(r.data.model_dump(), FAKE_INVOICES[1]["truth"])
check("wrong invoice scores lower", accuracy2 < 1.0)

# 8. Retry loop with the mock in "bad first" mode
os.environ["MOCK_BAD_FIRST"] = "1"
from core import mock_provider
mock_provider.counter["fresh_json_calls"] = 0
r = tools.reply_assistant("mock", "Hello again")
check("mock bad-first -> fixed on attempt 2", r.success and r.attempts == 2)
os.environ["MOCK_BAD_FIRST"] = "0"

# 9. Log file
lines = open(llm_client.LOG_FILE, encoding="utf-8").read().strip().split("\n")
check("calls_log.csv has a header and rows", lines[0].startswith("time,provider") and len(lines) > 5)

# 10. Friendly error when a key is missing
try:
    llm_client.chat("groq", [{"role": "user", "content": "hi"}]) if not os.getenv("GROQ_API_KEY") else None
    missing_ok = True if os.getenv("GROQ_API_KEY") else False
except llm_client.FriendlyError as e:
    missing_ok = "GROQ_API_KEY" in str(e)
check("missing key gives a clear message", missing_ok or os.getenv("GROQ_API_KEY"))

# 11. OpenAI is the default provider
for name in ["OPENAI_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "DEFAULT_PROVIDER", "USE_MOCK"]:
    os.environ.pop(name, None)
check("no keys -> default is mock", llm_client.default_provider() == "mock")
os.environ["GEMINI_API_KEY"] = "x"
os.environ["GROQ_API_KEY"] = "x"
check("only gemini+groq keys -> gemini first", llm_client.available_providers() == ["gemini", "groq", "mock"])
os.environ["OPENAI_API_KEY"] = "x"
check("with an OpenAI key -> openai is the default", llm_client.default_provider() == "openai")
check("openai is first in the list", llm_client.available_providers() == ["openai", "gemini", "groq", "mock"])
os.environ["DEFAULT_PROVIDER"] = "groq"
check("DEFAULT_PROVIDER=groq is respected", llm_client.available_providers()[0] == "groq")
os.environ["DEFAULT_PROVIDER"] = "openai"
os.environ["USE_MOCK"] = "1"
check("USE_MOCK=1 -> mock first", llm_client.available_providers()[0] == "mock")
for name in ["OPENAI_API_KEY", "GEMINI_API_KEY", "GROQ_API_KEY", "DEFAULT_PROVIDER", "USE_MOCK"]:
    os.environ.pop(name, None)

print(f"\nAll {passed} checks passed.")
