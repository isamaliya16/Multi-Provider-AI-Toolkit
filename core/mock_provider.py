"""
core/mock_provider.py
----------------
A FAKE AI provider. It needs no internet and no API key.

Use it to:
  * learn how the app works before you spend any free-tier quota
  * test the code (the tests in tests/ use it)

Every prompt in tools.py starts with a label like "[task: quiz]".
The mock reads that label and returns a matching answer.

Set MOCK_BAD_FIRST=1 in .env to make the mock give a broken answer on every
second fresh call. That lets you watch the retry loop fix it.
"""

import json
import os
import re

counter = {"fresh_json_calls": 0}

JSON_TASKS = ["reply", "dataset", "quiz", "story", "image_prompts", "invoice",
              "sentiment", "summary", "json_test"]


def _all_text(messages):
    parts = []
    for m in messages:
        if isinstance(m["content"], str):
            parts.append(m["content"])
        else:
            parts.extend(p.get("text", "") for p in m["content"] if p.get("type") == "text")
    return "\n".join(parts)


def _find(pattern, text, default=""):
    match = re.search(pattern, text, re.IGNORECASE)
    return match.group(1).strip() if match else default


def _good_answer(task, text):
    """Return the correct mock answer (as a Python object or plain text)."""
    if task == "reply":
        tone = _find(r"Tone:\s*(.+)", text, "friendly")
        return {
            "incoming_sentiment": {"label": "positive", "confidence": 0.82,
                                   "reasons": ["Friendly greeting", "Polite request"]},
            "replies": [f"({tone}) Sure, that works for me!",
                        f"({tone}) Thanks for letting me know, see you then.",
                        f"({tone}) Sounds good - I will confirm later today."],
        }
    if task == "dataset":
        n = int(_find(r"Number of rows:\s*(\d+)", text, "5"))
        cities = ["Ahmedabad", "Surat", "Vadodara", "Rajkot", "Pune"]
        return {"rows": [{"id": i + 1, "name": f"Student {i + 1}", "city": cities[i % 5],
                          "score": 50 + (i * 7) % 50} for i in range(n)]}
    if task == "quiz":
        n = int(_find(r"Number of questions:\s*(\d+)", text, "3"))
        notes = text.split("NOTES:")[-1]
        sentences = [s.strip() for s in re.split(r"[.\n]", notes) if len(s.strip()) > 25]
        wrong = ["It is not mentioned anywhere.", "It only works without internet.",
                 "It was invented in the year 1800."]
        questions = []
        for i in range(n):
            true_sentence = sentences[i % len(sentences)] if sentences else "No sentence found"
            options = wrong[:]
            options.insert(i % 4, true_sentence)
            questions.append({
                "question": f"Which statement is taken from the notes? (question {i + 1})",
                "options": options, "correct_index": i % 4,
                "explanation": "This sentence appears in the notes."})
        return {"questions": questions}
    if task == "story":
        idea = _find(r"Idea:\s*(.+)", text, "a brave little robot")
        return {
            "title": f"The Story of {idea[:30]}",
            "character_description": "a small round robot with blue eyes and a red scarf",
            "scenes": [
                {"title": "The Start", "text": f"Our hero begins the day: {idea}."},
                {"title": "The Problem", "text": "A big problem appears and the hero must think."},
                {"title": "The Happy End", "text": "The hero solves it with help from new friends."}],
        }
    if task == "image_prompts":
        n = int(_find(r"Number of scenes:\s*(\d+)", text, "3"))
        character = _find(r"Character:\s*(.+)", text, "a small robot")
        return {"prompts": [f"{character}, scene {i + 1}, colourful illustration" for i in range(n)]}
    if task == "invoice":
        from samples.make_sample_data import FAKE_INVOICES
        return FAKE_INVOICES[0]["truth"]
    if task == "sentiment":
        return {"label": "neutral", "confidence": 0.6, "reasons": ["Mock sentiment answer"]}
    if task == "summary":
        return {"title": "Weekly planning notes",
                "summary": "The team talked about the project deadline and who does what.",
                "action_items": ["Send the report on Friday", "Book a meeting room"]}
    if task == "json_test":
        return {"title": "Test title", "summary": "Test summary", "action_items": ["Do the thing"]}
    if task == "translate":
        return "[mock translation] " + _find(r"Text:\s*(.+)", text, "hello")
    if task == "describe":
        return "A mock description: this image shows some objects on a plain background."
    last_line = text.strip().split("\n")[-1]
    return "This is a mock reply to: " + last_line[:80]


def _break(task, good):
    """Make a wrong answer so we can test the retry loop."""
    if task == "invoice":
        bad = json.loads(json.dumps(good))
        bad["total"] = bad["total"] + 5          # sums no longer match
        return json.dumps(bad)
    text = json.dumps(good)
    return "```json\n" + text[: len(text) // 2]  # cut in half = malformed JSON


def mock_chat(messages, json_mode=False):
    text = _all_text(messages)
    task = _find(r"\[task:\s*(\w+)\]", text, "chat")
    answer = _good_answer(task, text)

    if task not in JSON_TASKS:
        return answer if isinstance(answer, str) else json.dumps(answer)

    is_retry = "was not valid" in messages[-1]["content"] if isinstance(messages[-1]["content"], str) else False
    if not is_retry:
        counter["fresh_json_calls"] += 1
        if os.getenv("MOCK_BAD_FIRST") == "1" and counter["fresh_json_calls"] % 2 == 1:
            return _break(task, answer)

    text_out = json.dumps(answer)
    if not json_mode:
        # Without JSON mode, real models often add chatter and code fences.
        return "Here is your JSON:\n```json\n" + text_out + "\n```"
    return text_out
