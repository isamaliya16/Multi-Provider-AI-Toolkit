"""
app/app.py - Multi-Provider AI Toolkit (Streamlit)

Run it with:   streamlit run app/app.py   (from the project folder)

Sidebar : choose the provider (Gemini / Groq / OpenAI / Mock) and the model name.
Tabs    : 1 Reply Assistant  2 JSON Generator  3 Quiz Maker  4 Story Image Creator  5 Invoice Extractor
Every call shows tokens, latency and an estimated cost, and is saved in logs/calls_log.csv.
"""

import hashlib
import json
import os
import sys

# This file is inside the app/ folder, so we tell Python where the project folder is.
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import pandas as pd
import streamlit as st

import tools
from core import llm_client

HERE = ROOT

st.set_page_config(page_title="Multi-Provider AI Toolkit", page_icon="🧰", layout="wide")
st.title("🧰 Multi-Provider AI Toolkit")
st.caption("Five AI tools. One provider switcher. Every answer is checked before you see it.")

# ---------------------------------------------------------------------------
# Sidebar: provider and model switcher
# ---------------------------------------------------------------------------
providers = llm_client.available_providers()      # the DEFAULT provider (OpenAI) is first
provider = st.sidebar.selectbox("Provider", providers, index=0)
if provider == "mock":
    st.sidebar.info("Demo mode: answers are fake. Add OPENAI_API_KEY to your .env file to use the real default model.")
    model_name = "mock-model"
else:
    model_name = st.sidebar.text_input("Model ID", value=llm_client.get_model(provider))
    llm_client.set_model(provider, model_name)
st.sidebar.write("Providers with a key:", ", ".join(p for p in providers if p != "mock") or "none yet")


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------
def show_usage(result):
    """One line under every result: tokens, latency, cost, retries."""
    attempts = getattr(result, "attempts", 1)
    st.caption(f"Provider: {result.provider} | Model: {result.model} | "
               f"Tokens in/out: {result.input_tokens}/{result.output_tokens} | "
               f"Latency: {result.latency:.2f}s | Cost: ${result.cost:.6f} | Attempts: {attempts}")


def run_safely(function, *args, **kwargs):
    """Run a tool. Show a clear message for bad key, rate limit or invalid answer."""
    try:
        result = function(*args, **kwargs)
    except llm_client.FriendlyError as error:
        st.error(str(error))
        return None
    except Exception as error:
        st.error(f"Something went wrong: {error}")
        return None
    if hasattr(result, "success") and not result.success:
        st.error(f"The AI answer failed validation after {result.attempts} attempts. "
                 f"Last problem: {result.error}")
        show_usage(result)
        return None
    return result


tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["💬 Reply Assistant", "🧾 JSON Generator", "📝 Quiz Maker", "🖼️ Story Image Creator", "📄 Invoice Extractor"])

# ---------------------------------------------------------------------------
# Tab 1: WhatsApp Reply Assistant
# ---------------------------------------------------------------------------
with tab1:
    st.subheader("WhatsApp Reply Assistant")
    st.write("Use made-up messages only. Never paste real private chats.")
    message = st.text_area("Incoming message", "Hey! Are we still meeting for lunch tomorrow?")
    col1, col2, col3, col4 = st.columns(4)
    relationship = col1.selectbox("Relationship", ["friend", "family", "teacher", "boss", "classmate"])
    tone = col2.selectbox("Tone", ["friendly", "formal", "funny", "apologetic", "firm", "romantic"])
    language = col3.selectbox("Language", ["English", "Hindi", "Gujarati", "Hinglish"])
    length = col4.selectbox("Length", ["short", "medium", "long"])
    if st.button("Suggest replies", key="reply_button"):
        with st.spinner("Thinking..."):
            result = run_safely(tools.reply_assistant, provider, message, relationship, tone, language, length)
        if result:
            sentiment = result.data.incoming_sentiment
            st.info(f"Sentiment of the incoming message: **{sentiment.label}** "
                    f"(confidence {sentiment.confidence:.0%}) - {', '.join(sentiment.reasons)}")
            for number, reply in enumerate(result.data.replies, start=1):
                st.success(f"Option {number}: {reply}")
            show_usage(result)

# ---------------------------------------------------------------------------
# Tab 2: JSON Generator
# ---------------------------------------------------------------------------
with tab2:
    st.subheader("JSON Generator")
    description = st.text_input("Describe the dataset", "students with name, city and exam score")
    n_rows = st.slider("Number of rows", 1, 20, 5)
    if st.button("Generate JSON", key="json_button"):
        with st.spinner("Generating..."):
            result = run_safely(tools.json_generator, provider, description, n_rows)
        if result:
            rows = result.data.rows
            st.dataframe(pd.DataFrame(rows))
            json_text = json.dumps(rows, indent=2, ensure_ascii=False)
            st.code(json_text, language="json")
            st.download_button("Download JSON", json_text, file_name="dataset.json", mime="application/json")
            show_usage(result)

# ---------------------------------------------------------------------------
# Tab 3: Notes Quiz Maker
# ---------------------------------------------------------------------------
with tab3:
    st.subheader("Notes Quiz Maker")
    sample_path = os.path.join(HERE, "data", "notes_sample.txt")
    default_notes = open(sample_path, encoding="utf-8").read() if os.path.exists(sample_path) else ""
    notes = st.text_area("Paste your study notes (200 to 800 words)", default_notes, height=220)
    words = tools.count_words(notes)
    st.caption(f"Word count: {words}")
    n_questions = st.slider("Number of questions", 3, 10, 5)
    if st.button("Make quiz", key="quiz_button"):
        if not 200 <= words <= 800:
            st.warning("Please use between 200 and 800 words of notes.")
        else:
            with st.spinner("Writing questions..."):
                result = run_safely(tools.quiz_maker, provider, notes, n_questions)
            if result:
                st.session_state["quiz"] = result.data.questions
                st.session_state["quiz_checked"] = False
                show_usage(result)

    if "quiz" in st.session_state:
        questions = st.session_state["quiz"]
        for i, q in enumerate(questions):
            st.radio(f"Q{i + 1}. {q.question}", q.options, index=None, key=f"answer_{i}")
        if st.button("Check my answers", key="check_button"):
            st.session_state["quiz_checked"] = True
        if st.session_state.get("quiz_checked"):
            score = 0
            for i, q in enumerate(questions):
                chosen = st.session_state.get(f"answer_{i}")
                right = q.options[q.correct_index]
                if chosen == right:
                    score += 1
                    st.success(f"Q{i + 1}: correct. {q.explanation}")
                else:
                    st.error(f"Q{i + 1}: the answer is '{right}'. {q.explanation}")
            st.metric("Your score", f"{score} / {len(questions)}")

# ---------------------------------------------------------------------------
# Tab 4: Story Image Creator
# ---------------------------------------------------------------------------
with tab4:
    st.subheader("Story Image Creator")
    st.write("Chain: idea -> story -> image prompts -> images -> storybook. "
             "Progress is saved, so a stopped run can continue.")
    if provider != "mock":
        st.caption("Images use Cloudflare Workers AI (FLUX.1 schnell). Add the Cloudflare keys to .env.")
    idea = st.text_input("Story idea", "a shy robot who learns to make friends")
    style = st.selectbox("Image style", ["watercolor", "cartoon", "pixel art", "paper cut-out", "comic book"])
    if st.button("Create storybook", key="story_button"):
        folder_id = hashlib.md5((idea + style + provider).encode()).hexdigest()[:8]
        folder = os.path.join(HERE, "generated", "story_" + folder_id)
        with st.status("Running the chain...", expanded=True) as status_box:
            def show_step(step, state, text):
                icon = {"running": "⏳", "done": "✅", "warning": "⚠️"}.get(state, "")
                status_box.write(f"{icon} **{step}**: {text}")
            try:
                checkpoint = tools.run_story_chain(provider, idea, style, folder, update=show_step)
                status_box.update(label="Storybook finished", state="complete")
            except Exception as error:
                status_box.update(label="The chain stopped", state="error")
                st.error(f"{error}. Click the button again to continue from the last saved step.")
                checkpoint = None
        if checkpoint:
            st.header(checkpoint["story"]["title"])
            for scene, image in zip(checkpoint["story"]["scenes"], checkpoint["images"]):
                st.image(os.path.join(folder, image["file"]), width=380)
                st.write(f"**{scene['title']}** - {scene['text']}")
                if image["status"] == "placeholder":
                    st.warning("This image failed, so a placeholder is shown.")
            st.caption(f"Total tokens: {checkpoint['tokens']} | Estimated cost: ${checkpoint['cost']:.6f} | "
                       f"Files saved in: generated/story_{folder_id}/ (open storybook.html)")

# ---------------------------------------------------------------------------
# Tab 5: Invoice Extractor
# ---------------------------------------------------------------------------
with tab5:
    st.subheader("Invoice Extractor")
    st.write("Use fake or public sample invoices only - never real ones.")
    files = st.file_uploader("Upload invoice images", type=["png", "jpg", "jpeg"], accept_multiple_files=True)
    if st.button("Extract data", key="invoice_button") and files:
        good, flagged = [], []
        for uploaded in files:
            with st.spinner(f"Reading {uploaded.name}..."):
                result = run_safely(tools.extract_invoice, provider, uploaded.getvalue(), tools.guess_mime(uploaded.name))
            if result:
                good.extend(tools.invoice_rows(result.data, uploaded.name))
                st.success(f"{uploaded.name}: all checks passed")
                show_usage(result)
            else:
                flagged.append(uploaded.name)
        st.session_state["invoice_rows"] = good
        st.session_state["invoice_flagged"] = flagged
    if st.session_state.get("invoice_flagged"):
        st.warning("Needs human review: " + ", ".join(st.session_state["invoice_flagged"]))
    if st.session_state.get("invoice_rows"):
        table = pd.DataFrame(st.session_state["invoice_rows"])
        st.dataframe(table)
        st.download_button("Download CSV", table.to_csv(index=False), file_name="invoices.csv", mime="text/csv")

# ---------------------------------------------------------------------------
# Extras: streaming demo and the call log
# ---------------------------------------------------------------------------
st.divider()
with st.expander("💬 Quick chat (streaming demo)"):
    question = st.text_input("Ask anything", "Explain tokens in two sentences.", key="stream_question")
    if st.button("Ask", key="stream_button"):
        try:
            reply = llm_client.chat(provider, [{"role": "user", "content": question}], stream=True, task="stream_demo")
            st.write_stream(reply)
            show_usage(reply.result)
            st.caption(f"Time to first token: {reply.result.first_token_time or 0:.2f}s")
        except llm_client.FriendlyError as error:
            st.error(str(error))

with st.expander("📊 Last 10 calls (logs/calls_log.csv)"):
    if os.path.exists(llm_client.LOG_FILE):
        log = pd.read_csv(llm_client.LOG_FILE)
        st.dataframe(log.tail(10))
