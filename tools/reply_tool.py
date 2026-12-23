"""
reply_tool.py - Tool 1: WhatsApp Reply Assistant (a prompt template with 5 variables).
"""

from core.schemas import ReplySet
from tools.helpers import ask


REPLY_SYSTEM = """[task: reply]
You help a student reply to WhatsApp messages. Give exactly 3 different reply options
and the sentiment of the incoming message. Keep the replies natural, like real chat."""


REPLY_TEMPLATE = """Incoming message: {message}
Relationship: {relationship}
Tone: {tone}
Language: {language}
Length: {length}
Write the 3 replies in the language above, in the tone above, with the length above."""


def reply_assistant(provider, message, relationship="friend", tone="friendly",
                    language="English", length="short"):
    user = REPLY_TEMPLATE.format(message=message, relationship=relationship, tone=tone,
                                 language=language, length=length)
    return ask(ReplySet, REPLY_SYSTEM, user, provider, "reply_assistant")
