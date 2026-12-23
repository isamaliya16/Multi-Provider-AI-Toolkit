"""
core/llm_client.py
-------------
ONE simple function - chat() - that talks to Gemini, Groq, OpenAI or a fake
"mock" provider. Every other file in this project uses it.

Why does this work for different companies?
Gemini and Groq both offer an "OpenAI-compatible" address (base_url), so the
same `openai` Python package can talk to all of them. We only change the
base_url, the API key and the model name.
"""

import base64
import csv
import os
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Optional

import openai
from dotenv import load_dotenv
from openai import OpenAI

HERE = os.path.dirname(os.path.abspath(__file__))     # the core/ folder
ROOT = os.path.dirname(HERE)                           # the project folder
load_dotenv(os.path.join(ROOT, ".env"))                # reads your secret keys from .env

LOG_FILE = os.path.join(ROOT, "logs", "calls_log.csv")
LOG_COLUMNS = ["time", "provider", "model", "task", "input_tokens", "output_tokens",
               "latency_s", "cost_usd", "success", "retries", "error"]

# ---------------------------------------------------------------------------
# 1. Provider settings
# ---------------------------------------------------------------------------
PROVIDERS = {
    "gemini": {
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai/",
        "key_env": "GEMINI_API_KEY",
        "model_env": "GEMINI_MODEL", "default_model": "gemini-3.5-flash-lite",
        "vision_env": "GEMINI_MODEL", "default_vision": "gemini-3.5-flash-lite",
        "price_in_env": "PRICE_GEMINI_IN", "price_out_env": "PRICE_GEMINI_OUT",
    },
    "groq": {
        "base_url": "https://api.groq.com/openai/v1",
        "key_env": "GROQ_API_KEY",
        "model_env": "GROQ_MODEL", "default_model": "openai/gpt-oss-120b",
        "vision_env": "GROQ_VISION_MODEL",
        "default_vision": "qwen/qwen3.6-27b",
        "price_in_env": "PRICE_GROQ_IN", "price_out_env": "PRICE_GROQ_OUT",
    },
    "openai": {  # the DEFAULT provider of this project
        "base_url": None,
        "key_env": "OPENAI_API_KEY",
        "model_env": "OPENAI_MODEL", "default_model": "gpt-4o-mini",
        "vision_env": "OPENAI_MODEL", "default_vision": "gpt-4o-mini",
        "price_in_env": "PRICE_OPENAI_IN", "price_out_env": "PRICE_OPENAI_OUT",
    },
}

# The app's sidebar can change the model name here while the app is running.
MODEL_OVERRIDE = {}


def set_model(provider, model):
    """Use a different model name for this provider (used by the sidebar)."""
    if model:
        MODEL_OVERRIDE[provider] = model


def get_model(provider, vision=False):
    """Return the model name we should use."""
    if provider == "mock":
        return "mock-model"
    info = PROVIDERS[provider]
    if provider in MODEL_OVERRIDE and not (vision and provider == "groq"):
        return MODEL_OVERRIDE[provider]
    if vision:
        return os.getenv(info["vision_env"], info["default_vision"])
    return os.getenv(info["model_env"], info["default_model"])


def get_prices(provider):
    """Return (price_in, price_out) in USD per 1 million tokens."""
    if provider == "mock":
        return 0.0, 0.0
    info = PROVIDERS[provider]
    return float(os.getenv(info["price_in_env"], "0")), float(os.getenv(info["price_out_env"], "0"))


# The order we prefer when we look for providers. OpenAI (ChatGPT's API) comes first.
PREFERRED_ORDER = ["openai", "gemini", "groq"]


def has_key(provider):
    return bool(os.getenv(PROVIDERS[provider]["key_env"], "").strip())


def default_provider():
    """
    The provider used everywhere we need ONE model (the main provider).
    1. DEFAULT_PROVIDER from .env (default value: openai), if it has a key
    2. otherwise the first provider that has a key (openai, gemini, groq)
    3. otherwise "mock" (the fake demo provider)
    """
    if os.getenv("USE_MOCK") == "1":
        return "mock"
    wanted = os.getenv("DEFAULT_PROVIDER", "openai").strip().lower()
    if wanted == "mock":
        return "mock"
    if wanted in PROVIDERS and has_key(wanted):
        return wanted
    for name in PREFERRED_ORDER:
        if has_key(name):
            return name
    return "mock"


def available_providers():
    """
    Providers that can be used, with the DEFAULT provider first and "mock" last
    (or "mock" first when USE_MOCK=1).
    """
    found = [name for name in PREFERRED_ORDER if has_key(name)]
    first = default_provider()
    if first in found:
        found.remove(first)
        found.insert(0, first)
    if os.getenv("USE_MOCK") == "1":
        return ["mock"] + found
    return found + ["mock"]


# ---------------------------------------------------------------------------
# 2. Result objects and friendly errors
# ---------------------------------------------------------------------------
@dataclass
class LLMResult:
    """Everything we want to know about ONE call."""
    text: str = ""
    provider: str = ""
    model: str = ""
    input_tokens: int = 0
    output_tokens: int = 0
    latency: float = 0.0              # total seconds
    first_token_time: Optional[float] = None   # seconds until the first piece (streaming only)
    cost: float = 0.0                 # estimated USD


class FriendlyError(Exception):
    """An error message that a beginner can understand."""


def explain_error(error, provider):
    """Turn a scary API error into a short, clear message."""
    key_name = PROVIDERS[provider]["key_env"] if provider in PROVIDERS else "API key"
    if isinstance(error, openai.AuthenticationError):
        return f"Bad API key for {provider}. Check {key_name} in your .env file."
    if isinstance(error, openai.RateLimitError):
        return f"Rate limit reached on {provider}. Wait a minute and try again, or switch provider."
    if isinstance(error, openai.NotFoundError):
        return f"{provider} says this model does not exist. Check the model ID in .env (they change often)."
    if isinstance(error, openai.BadRequestError):
        return f"{provider} rejected the request: {error}"
    if isinstance(error, openai.APIConnectionError):
        return "Cannot reach the provider. Check your internet connection."
    return f"Unexpected error from {provider}: {error}"


def estimate_tokens(text):
    """Rough guess when the provider does not tell us: about 4 characters per token."""
    return max(1, len(text) // 4)


def count_tokens(text):
    """Count tokens with tiktoken. Returns (number, method)."""
    try:
        import tiktoken
        encoder = tiktoken.get_encoding("o200k_base")
        return len(encoder.encode(text)), "tiktoken"
    except Exception:
        return estimate_tokens(text), "estimate (tiktoken not available)"


def messages_to_text(messages):
    """Join all text in a message list (used for rough token estimates)."""
    parts = []
    for m in messages:
        if isinstance(m["content"], str):
            parts.append(m["content"])
        else:
            parts.extend(p.get("text", "") for p in m["content"] if p.get("type") == "text")
    return "\n".join(parts)


def has_image(messages):
    for m in messages:
        if isinstance(m["content"], list):
            if any(p.get("type") == "image_url" for p in m["content"]):
                return True
    return False


# ---------------------------------------------------------------------------
# 3. Logging every call to calls_log.csv
# ---------------------------------------------------------------------------
def log_call(result, task="chat", success=True, retries=0, error=""):
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    new_file = not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        if new_file:
            writer.writerow(LOG_COLUMNS)
        writer.writerow([
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"), result.provider, result.model, task,
            result.input_tokens, result.output_tokens, round(result.latency, 3),
            round(result.cost, 6), success, retries, error,
        ])


def make_cost(provider, input_tokens, output_tokens):
    price_in, price_out = get_prices(provider)
    return (input_tokens * price_in + output_tokens * price_out) / 1_000_000


# ---------------------------------------------------------------------------
# 4. The main function: chat()
# ---------------------------------------------------------------------------
def make_client(provider):
    info = PROVIDERS[provider]
    key = os.getenv(info["key_env"], "").strip()
    if not key:
        raise FriendlyError(f"No key for {provider}. Add {info['key_env']} to your .env file.")
    return OpenAI(api_key=key, base_url=info["base_url"], max_retries=0)


RATE_LIMIT_WAITS = [2, 4]    # seconds to wait before retry 1 and retry 2


def call_with_retry(function, provider):
    """Free tiers answer "429 rate limit" when we are too fast. We wait a little and try again."""
    for attempt in range(len(RATE_LIMIT_WAITS) + 1):
        try:
            return function()
        except openai.RateLimitError:
            if attempt == len(RATE_LIMIT_WAITS):
                raise
            wait = RATE_LIMIT_WAITS[attempt]
            print(f"Rate limit on {provider}. Retrying in {wait} seconds ({attempt + 1}/{len(RATE_LIMIT_WAITS)})...")
            time.sleep(wait)


def chat(provider, messages, stream=False, **params):
    """
    Send messages to a provider and get the answer.

    provider : "gemini", "groq", "openai" or "mock"
    messages : [{"role": "system"/"user"/"assistant", "content": "..."}]
    stream   : False -> returns an LLMResult
               True  -> returns a StreamReply (loop over it to get text pieces)
    params   : temperature=0.7, max_tokens=500 ... are passed to the provider.
               Special extras (not sent to the provider):
                 json_mode=True  ask for JSON output
                 task="name"     label used in calls_log.csv
                 retries=0       how many retries happened (for the log)
                 log=False       do not write to the log
    """
    json_mode = params.pop("json_mode", False)
    task = params.pop("task", "chat")
    retries = params.pop("retries", 0)
    should_log = params.pop("log", True)
    model = params.pop("model", None) or get_model(provider, vision=has_image(messages))

    if provider == "mock":
        from core.mock_provider import mock_chat
        return _mock_call(mock_chat, messages, json_mode, stream, task, retries, should_log)

    client = make_client(provider)
    if json_mode:
        params["response_format"] = {"type": "json_object"}

    if stream:
        return StreamReply(client, provider, model, messages, params, task, retries, should_log)

    start = time.time()
    try:
        response = call_with_retry(
            lambda: client.chat.completions.create(model=model, messages=messages, **params), provider)
    except Exception as error:
        message = explain_error(error, provider)
        failed = LLMResult(provider=provider, model=model, latency=time.time() - start)
        if should_log:
            log_call(failed, task, success=False, retries=retries, error=message)
        raise FriendlyError(message)

    text = response.choices[0].message.content or ""
    usage = response.usage
    in_tokens = usage.prompt_tokens if usage else estimate_tokens(messages_to_text(messages))
    out_tokens = usage.completion_tokens if usage else estimate_tokens(text)
    result = LLMResult(text=text, provider=provider, model=model, input_tokens=in_tokens,
                       output_tokens=out_tokens, latency=time.time() - start,
                       cost=make_cost(provider, in_tokens, out_tokens))
    if should_log:
        log_call(result, task, success=True, retries=retries)
    return result


class StreamReply:
    """
    Streaming answer. Use it like this:
        reply = chat("groq", messages, stream=True)
        for piece in reply:
            print(piece, end="")
        print(reply.result.first_token_time, reply.result.latency)
    """

    def __init__(self, client, provider, model, messages, params, task, retries, should_log):
        self.client, self.provider, self.model = client, provider, model
        self.messages, self.params = messages, params
        self.task, self.retries, self.should_log = task, retries, should_log
        self.result = None

    def __iter__(self):
        start = time.time()
        first = None
        text = ""
        usage = None
        try:
            stream = call_with_retry(lambda: self.client.chat.completions.create(
                model=self.model, messages=self.messages, stream=True,
                stream_options={"include_usage": True}, **self.params), self.provider)
            for chunk in stream:
                if getattr(chunk, "usage", None):
                    usage = chunk.usage
                if chunk.choices and chunk.choices[0].delta.content:
                    piece = chunk.choices[0].delta.content
                    if first is None:
                        first = time.time() - start
                    text += piece
                    yield piece
        except Exception as error:
            message = explain_error(error, self.provider)
            failed = LLMResult(provider=self.provider, model=self.model, latency=time.time() - start)
            if self.should_log:
                log_call(failed, self.task, success=False, retries=self.retries, error=message)
            raise FriendlyError(message)

        in_tokens = usage.prompt_tokens if usage else estimate_tokens(messages_to_text(self.messages))
        out_tokens = usage.completion_tokens if usage else estimate_tokens(text)
        self.result = LLMResult(text=text, provider=self.provider, model=self.model,
                                input_tokens=in_tokens, output_tokens=out_tokens,
                                latency=time.time() - start, first_token_time=first,
                                cost=make_cost(self.provider, in_tokens, out_tokens))
        if self.should_log:
            log_call(self.result, self.task, success=True, retries=self.retries)


def _mock_call(mock_chat, messages, json_mode, stream, task, retries, should_log):
    """The fake provider: same outputs as chat(), no internet needed."""
    start = time.time()
    time.sleep(0.05)
    text = mock_chat(messages, json_mode)
    in_tokens = estimate_tokens(messages_to_text(messages))
    out_tokens = estimate_tokens(text)
    result = LLMResult(text=text, provider="mock", model="mock-model", input_tokens=in_tokens,
                       output_tokens=out_tokens, latency=time.time() - start, cost=0.0)
    if should_log:
        log_call(result, task, success=True, retries=retries)
    if not stream:
        return result

    class MockStream:
        def __init__(self):
            self.result = None

        def __iter__(self):
            for word in text.split(" "):
                time.sleep(0.01)
                yield word + " "
            result.first_token_time = 0.05
            self.result = result

    return MockStream()


# ---------------------------------------------------------------------------
# 5. Images (vision)
# ---------------------------------------------------------------------------
def image_to_data_url(image_bytes, mime="image/png"):
    """Turn image bytes into a text string that can be sent inside a message."""
    encoded = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime};base64,{encoded}"


def make_image_message(prompt, images, system=None):
    """
    Build a message list with a text prompt and one or more images.
    images = list of (image_bytes, mime_type)
    """
    content = [{"type": "text", "text": prompt}]
    for image_bytes, mime in images:
        content.append({"type": "image_url", "image_url": {"url": image_to_data_url(image_bytes, mime)}})
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": content})
    return messages


# ---------------------------------------------------------------------------
# 6. Gemini's own JSON mode (needed for Task 4: response_mime_type + response_schema)
# ---------------------------------------------------------------------------
def gemini_native_json(prompt, schema_class, provider="gemini", task="gemini_native_json"):
    """Gemini JSON mode with a schema, using the google-genai package."""
    if provider == "mock":
        from core.mock_provider import mock_chat
        return _mock_call(mock_chat, [{"role": "user", "content": prompt}], True, False, task, 0, True)

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise FriendlyError("No key for gemini. Add GEMINI_API_KEY to your .env file.")
    from google import genai
    model = get_model("gemini")
    start = time.time()
    try:
        client = genai.Client(api_key=key)
        response = client.models.generate_content(
            model=model, contents=prompt,
            config={"response_mime_type": "application/json", "response_schema": schema_class})
    except Exception as error:
        failed = LLMResult(provider="gemini", model=model, latency=time.time() - start)
        log_call(failed, task, success=False, error=str(error)[:200])
        raise FriendlyError(f"Gemini native JSON mode failed: {error}")

    usage = response.usage_metadata
    in_tokens = getattr(usage, "prompt_token_count", 0) or estimate_tokens(prompt)
    out_tokens = getattr(usage, "candidates_token_count", 0) or estimate_tokens(response.text or "")
    result = LLMResult(text=response.text or "", provider="gemini", model=model,
                       input_tokens=in_tokens, output_tokens=out_tokens,
                       latency=time.time() - start, cost=make_cost("gemini", in_tokens, out_tokens))
    log_call(result, task, success=True)
    return result
