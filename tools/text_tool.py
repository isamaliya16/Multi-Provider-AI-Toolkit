"""
text_tool.py - notes to JSON, sentiment and translation (Tasks 4 and 6).
"""

from core import llm_client
from core.schemas import NotesSummary, Sentiment
from tools.helpers import ask


def summarize_notes(provider, notes):
    system = "[task: summary]\nTurn messy notes into clean JSON."
    return ask(NotesSummary, system, "Notes:\n" + notes, provider, "notes_to_json")


def analyze_sentiment(provider, text):
    system = "[task: sentiment]\nClassify the sentiment of the message. The message may be Hinglish."
    return ask(Sentiment, system, "Message: " + text, provider, "sentiment")


def translate(provider, text, target_language):
    messages = [{"role": "system", "content": "[task: translate]\nTranslate the text. Reply with the translation only."},
                {"role": "user", "content": f"Translate to {target_language}.\nText: {text}"}]
    return llm_client.chat(provider, messages, task="translate")
