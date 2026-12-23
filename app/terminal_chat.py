"""
app/terminal_chat.py - a chatbot in the terminal (Task 2).

Run:  python app/terminal_chat.py            (uses the default provider: OpenAI)
      python app/terminal_chat.py groq
Type /quit to stop.

The model is STATELESS: it remembers nothing. We keep the history in a list and
send the WHOLE list every time. To keep the cost low we only keep the last N turns.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))   # project folder

from core import llm_client

MAX_TURNS = 4   # keep only the last 4 user+assistant pairs

provider = sys.argv[1] if len(sys.argv) > 1 else llm_client.default_provider()
print(f"Chatting with {provider}. Type /quit to stop.")

system = {"role": "system", "content": "You are a friendly tutor. Keep answers short."}
history = []   # the user/assistant messages

while True:
    text = input("\nYou: ")
    if text.strip() == "/quit":
        break
    history.append({"role": "user", "content": text})
    history = history[-MAX_TURNS * 2:]            # trim the old turns
    messages = [system] + history                 # resend EVERYTHING each time

    print("Bot: ", end="", flush=True)
    reply = llm_client.chat(provider, messages, stream=True, task="terminal_chat")
    for piece in reply:
        print(piece, end="", flush=True)
    print()
    history.append({"role": "assistant", "content": reply.result.text})
    r = reply.result
    print(f"   [tokens in/out: {r.input_tokens}/{r.output_tokens} | first token: "
          f"{r.first_token_time or 0:.2f}s | total: {r.latency:.2f}s]")
