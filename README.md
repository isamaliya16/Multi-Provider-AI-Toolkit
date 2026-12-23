<p align="center"><img src="docs/assets/title_bar.svg" alt="Multi-Provider AI Toolkit: one app, three providers, five tools, every answer checked" width="100%"></p>

<div align="center">

[![Status](https://img.shields.io/badge/Status-In%20Progress-D98E04?style=for-the-badge&logo=checkmarx&logoColor=white)](#-results-summary)
[![Project](https://img.shields.io/badge/Project-PR--2-4F8FD9?style=for-the-badge&logo=academia&logoColor=white)](#)
[![Providers](https://img.shields.io/badge/Providers-OpenAI%20%7C%20Gemini%20%7C%20Groq-2E9E6B?style=for-the-badge&logo=openai&logoColor=white)](#-about-this-project)
[![Images](https://img.shields.io/badge/Images-Cloudflare%20FLUX.1%20schnell-8E75B2?style=for-the-badge&logo=cloudflare&logoColor=white)](#-about-this-project)

![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-412991?style=flat-square&logo=openai&logoColor=white)
![Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=flat-square&logo=googlegemini&logoColor=white)
![Groq](https://img.shields.io/badge/Groq-F55036?style=flat-square)
![Pydantic](https://img.shields.io/badge/Pydantic-E92063?style=flat-square&logo=pydantic&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?style=flat-square&logo=jupyter&logoColor=white)

**[🚀 Quick Start](#-quick-start)** · **[🧩 App Guide](#-app-guide)** · **[📈 Results](#-results-summary)** · **[🧠 Glossary](#-glossary-for-beginners)** · **[📚 Docs](#-documentation)** · **[❓ FAQ](#-faq)** · **[🎬 Video](#-video-walkthrough)**

</div>

<p align="center"><img src="docs/assets/stat_cards.svg" alt="The project in four numbers" width="100%"></p>

## 🧭 Start Here

| I want to... | Go to |
|:---|:---|
| Run the app in about 10 minutes | [🚀 Quick Start](#-quick-start) |
| Understand every tab and setting | [🧩 App Guide](#-app-guide) |
| See what the experiments found | [📈 Results Summary](#-results-summary) |
| Learn words like *token* or *rate limit* | [🧠 Glossary](#-glossary-for-beginners) |
| Read the setup, GitHub and video steps | [📚 Documentation](#-documentation) |
| Fix an error message | [🔧 Troubleshooting](#-troubleshooting) |

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🎬 Video Walkthrough

<div align="center">

[![Watch the Project Walkthrough](https://img.shields.io/badge/▶%20Watch%20Full%20Walkthrough-Google%20Drive-4285F4?style=for-the-badge&logo=google-drive&logoColor=white)](#)

🎥 **A complete video explanation (face + screen, 5–10 min)** covering tokens and cost (and why Gujarati costs more), why a chat model is stateless, JSON mode versus a schema and why we still validate, the Pydantic retry loop with a real example, how the story chain handles failure, how vision models receive images, the invoice results and where they fail, the provider comparison with my pick, and a **live demo** of the provider switch, the quiz maker, the story chain and the invoice extractor.

> 📌 *Click the button above or [open the video directly →](#)*

</div>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🎯 About This Project

> One question can be sent to many AI providers, but each one is a little different: its speed, its price, its limits, and how well it follows a format. The best way to learn this is to **put them behind one function, check every answer, and measure**.

**Multi-Provider AI Toolkit** is a small Streamlit app with a **provider switcher** and five tools. It **trains nothing**. OpenAI (ChatGPT's API) is the default provider, and Gemini and Groq are used for comparison.

<div align="center">

| 1️⃣ Ask | 2️⃣ Check | 3️⃣ Measure |
|:---:|:---:|:---:|
| Send one request to **OpenAI, Gemini or Groq** through the same `chat()` function | Force **JSON**, validate it with **Pydantic**, and **retry** with the error message if it is wrong | **Log every call** (tokens, latency, cost, retries) and compare the providers |

</div>

### 🧭 How the pieces fit

<p align="center"><img src="docs/assets/architecture.svg" alt="How the Multi-Provider AI Toolkit works" width="100%"></p>

### 🔁 The validate-and-retry loop

<p align="center"><img src="docs/assets/retry_loop.svg" alt="The validate and retry loop in five steps" width="100%"></p>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🚀 Quick Start

<details open>
<summary><b>Step by step (about 10 minutes)</b></summary>

**1. Create a virtual environment and install**
```bash
python -m venv venv
venv\Scripts\activate            # Windows (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

**2. Add your keys**
```bash
copy .env.example .env           # Mac/Linux: cp .env.example .env
```
Open `.env` and paste your keys there. **Never** type a key into `.env.example` and never commit `.env`.

| Key | Where to get it | Needed for |
|:---|:---|:---|
| `OPENAI_API_KEY` | [platform.openai.com](https://platform.openai.com/api-keys) (the API, not the ChatGPT chat login) | **The default provider** |
| `GEMINI_API_KEY` | [Google AI Studio](https://aistudio.google.com/apikey) (free) | Comparison tasks |
| `GROQ_API_KEY` | [console.groq.com](https://console.groq.com/keys) (free) | Comparison tasks |
| `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID` | free Cloudflare account, Workers AI | Story pictures |

**3. Make the sample data**
```bash
python samples/make_sample_data.py   # fake invoices, sample images, notes, 10 test messages
```

**4. Run it**
```bash
streamlit run app/app.py                       # the app (provider switcher is in the left panel)
jupyter notebook notebooks/GenAI_PR2.ipynb     # the experiments (Kernel > Restart & Run All)
python app/terminal_chat.py                    # optional: chat in the terminal
```
No key yet? The app and the notebook switch to a **fake demo provider** (`mock`) on their own, so you can explore every screen first.
</details>

<details>
<summary><b>✅ How do I know it works?</b></summary>

- `python tests/test_offline.py` prints `All 23 checks passed.`
- The notebook's setup cell prints `Providers found: ['openai', 'gemini', 'groq', 'mock']` (OpenAI first). If you only see `['mock']`, your `.env` was not found: see [Troubleshooting](#-troubleshooting).
- The app opens in your browser with **OpenAI** selected at the top of the left panel.
- In **Reply Assistant**, press **Suggest replies**. You see a sentiment box, 3 replies and a line with tokens, latency and cost.
- `logs/calls_log.csv` gets a new row for every call.
</details>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🧩 App Guide

```mermaid
flowchart TD
  A([I open the app]) --> B[Pick a provider in the left panel]
  B --> C{What do I want to do?}
  C -->|Reply to a chat message| D[Reply Assistant]
  C -->|Make fake data| E[JSON Generator]
  C -->|Test myself on my notes| F[Quiz Maker]
  C -->|Turn an idea into a picture book| G[Story Image Creator]
  C -->|Read a bill from a picture| H[Invoice Extractor]
  D --> I[Answer + tokens, latency, cost]
  E --> I
  F --> I
  G --> I
  H --> I
  I --> J[(logs/calls_log.csv)]
```

### ⚙️ The left panel

| Control | What it does |
|:---|:---|
| **Provider** | `openai` (default), `gemini`, `groq` or `mock`. Only providers with a key in `.env` appear, and `mock` is always there |
| **Model ID** | The model name sent to the provider. It starts from the value in `.env` and you can change it while the app runs |
| **Demo info box** | Appears when `mock` is selected: answers are fake and cost nothing |

### 🗂️ The five tabs

| Tab | What you do there |
|:---|:---|
| **💬 Reply Assistant** | Paste a **made-up** message, choose relationship, tone, language (English, Hindi, Gujarati, Hinglish) and length. You get the message's sentiment and 3 reply options |
| **🧾 JSON Generator** | Describe a dataset and a row count. You get a checked table and a **download button** for the JSON |
| **📝 Quiz Maker** | Paste 200 to 800 words of notes and choose how many questions. Answer the multiple-choice questions, press **Check my answers** and see your score with explanations |
| **🖼️ Story Image Creator** | Type an idea and pick a style. The chain writes a story, makes image prompts, draws the pictures and builds a storybook page. Progress is saved, so a stopped run can continue |
| **📄 Invoice Extractor** | Upload invoice pictures. You get a table, a **CSV download**, and a "needs human review" list for invoices whose numbers do not add up |

Under the tabs there are two extras: **💬 Quick chat (streaming demo)** shows the answer being typed live, and **📊 Last 10 calls** shows the end of `logs/calls_log.csv`.

<details>
<summary><b>🎓 A 5-minute tour for beginners</b></summary>

1. Open the app and leave the provider on **OpenAI** (or **mock** if you have no key).
2. In **Reply Assistant** press **Suggest replies** and read the tokens, latency and cost line.
3. Change the provider to **Groq** and press the button again. Compare the speed.
4. In **Quiz Maker** press **Make quiz**, answer a few questions and press **Check my answers**.
5. Open **Last 10 calls** to see every call you just made.
6. Open the notebook and look at the call-log analysis at the end (Task 10).
</details>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 📍 Full Project Journey

<p align="center"><img src="docs/assets/journey.svg" alt="The ten tasks" width="100%"></p>

<div align="center">

| Task | Focus | Key Output |
|:---:|:---|:---|
| 🔑 **1** | Keys, tokens, the OpenAI platform | `.env` safety · token table for 5 texts (English, Hindi, Gujarati, code, emoji) |
| 💬 **2** | Chat client, multi-turn, streaming | Stateless proof · history trimming plot · time to first token · latency of 5 prompts |
| ⚖️ **3** | Provider comparison and cost | Sourced comparison table · monthly cost of 30,000 replies · two recommendations |
| 🧾 **4** | Structured output and JSON modes | 3 modes × 20 runs · parse and schema success · messy notes to JSON |
| 🛡️ **5** | Pydantic and malformed-JSON retries | `get_structured()` · forced bad output proof · 20 real calls per provider |
| 🎛️ **6** | Templates, tone, sentiment, translation | 5-variable template · 6 tones · 10 sentiments (with Hinglish) · back-translation |
| 🧰 **7** | Reply Assistant, JSON Generator, Quiz Maker | 10 messages · validated dataset · 10 questions checked against the notes |
| 🖼️ **8** | Story Image Creator (API chain) | Real story + 4 FLUX pictures · retries · checkpoint · placeholder · prompt comparison |
| 👁️ **9** | Vision AI and Invoice Extractor | Describer · document analyzer · 5-image vision test · invoice accuracy with human review |
| 🏁 **10** | Integrated app and call-log analysis | Switcher + 5 tabs · every call logged · fastest, cheapest, most valid-JSON provider |

</div>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 📈 Results Summary

> [!WARNING]
> Every number below comes from **one run** (checked 20 Dec 2026) on **free or low-cost tiers**. Speed changes from hour to hour: Gemini averaged **0.85 s** in one run and **6.12 s** in another. Small gaps are **noise**, not proof.

### Speed, reliability and cost of the three providers

<div align="center">

<img src="docs/assets/results_chart.svg" alt="Average latency and monthly cost of the three providers" width="100%">

| Provider (model) | Avg latency, 5 prompts | Retry test, 20 calls (attempt 1 / 2 / 3 / failed) | Monthly cost, 30,000 replies |
|:---|:---:|:---:|:---:|
| **OpenAI** `gpt-4o-mini` (default) | 1.39 s | 16 / 4 / 0 / 0 | **$4.05** |
| **Groq** `openai/gpt-oss-120b` | **0.48 s** | **20 / 0 / 0 / 0** | $6.17 |
| **Gemini** `gemini-3.5-flash-lite` | 6.12 s | 16 / 0 / 0 / 4 | $13.95 (paid tier; free tier $0 with limits) |

*Groq was the fastest and cleanest. OpenAI was the cheapest on paid prices and steady. Gemini's four "failed" calls are API errors (most likely rate limits), not bad JSON.*

</div>

### Tokens for the same sentence in five kinds of text

<div align="center">

| Text | Characters | Tokens (tiktoken) | Characters per token | OpenAI reported | Gemini reported | Groq reported |
|:---|:---:|:---:|:---:|:---:|:---:|:---:|
| English | 55 | 8 | 6.88 | 15 | 9 | 79 |
| Hindi | 57 | 17 | 3.35 | 24 | 16 | 88 |
| Gujarati | 53 | 18 | 2.94 | 25 | 20 | 89 |
| Code | 48 | 20 | 2.40 | 27 | 24 | 91 |
| Emoji | 9 | 10 | 0.90 | 17 | 9 | 81 |

*OpenAI's number is always tiktoken + 7 and Groq's is tiktoken + 71: fixed chat overhead.*

</div>

<details>
<summary><b>📊 More results: streaming, history, JSON modes, text tools, vision, invoices, call log</b></summary>
<br>

**Streaming (time to first token / total time)**

| Provider | First token | Total |
|:---|:---:|:---:|
| OpenAI | 0.96 – 1.11 s | 1.82 – 2.08 s |
| Groq | 0.45 – 0.74 s | 0.53 – 0.79 s |
| Gemini | 5.50 – 8.12 s | 5.68 – 8.40 s |

**Stateless chat and trimming:** without the history OpenAI could not say the user's name; with it, it answered correctly. Sending the full history grew the input from **12 to 520 tokens** in 8 turns (about 72 per turn). Sending only the last 2 turns stayed near **148 tokens**: a **72 % saving**.

**JSON modes, 20 runs each** *(from the earlier real run; refresh after re-running Task 4)*

| Provider | Mode | Parse / schema valid | API errors |
|:---|:---|:---:|:---:|
| Gemini | prompt-only | 100 % / 100 % | 0 |
| Gemini | JSON mode | 95 % / 95 % | 1 |
| Gemini | native schema | 10 % / 10 % | 18 ⏳ |
| Groq | prompt-only, JSON mode | 100 % / 100 % | 0 |
| OpenAI | prompt-only, JSON mode | 100 % / 100 % | 0 |

**Text tools (OpenAI)**

| Check | Result |
|:---|:---|
| Reply Assistant on 10 made-up messages | ✅ 10 of 10 valid (sentiment + exactly 3 replies) |
| Sentiment on 10 messages incl. 2 Hinglish | ✅ 5 neutral, 3 negative, 2 positive. Confidence 0.70 – 0.95 |
| Same message, two prompts | ⚠️ 3 of 10 got a different label: borderline messages are not stable |
| JSON Generator (5 book rows) | ✅ valid, needed 2 attempts |
| Quiz Maker (257 words, 10 questions) | ✅ valid on attempt 1, **10 of 10 answerable from the notes** |
| Translation EN → HI → GU → EN | ⚠️ Hindi natural; Gujarati had problems in about 4 of 5 sentences that back-translation did **not** catch |
| Native-speaker ratings (1 – 5) | ⏳ to be added |

**Story Image Creator:** OpenAI wrote *"Rosie the Shy Robot"* (4 scenes), Cloudflare FLUX.1 schnell drew **4 real pictures** (`['ok', 'ok', 'ok', 'ok']`) with the same silver robot, blue scarf and heart antenna in every scene. Prompt test (draft ratings): vague **2/5**, detailed **4/5**, style-specified **4/5**.

**Vision and invoices**

| Check | Result |
|:---|:---|
| Chart description (OpenAI) | ⚠️ said sales rose *steadily*, but October dropped (160 after 170) |
| Menu analyzer | ✅ all 4 dishes and prices correct, 3 useful questions |
| 5-image test, average latency | OpenAI **3.19 s**, Gemini **5.68 s**, Groq ⏳ (its old vision model was retired) |
| Invoice Extractor, 3 fake invoices | ✅ **100 %** field accuracy, attempt 1, nothing flagged |
| Invoices 4 – 6 (public templates) | ⏳ to be added with hand-typed ground truth |

**Call log:** 644 calls, 468 with real providers. Average latency: Groq 1.61 s, OpenAI 2.20 s, Gemini 4.30 s. First-try valid JSON: Groq 100 %, Gemini 100 %, OpenAI 91.8 %. Success rates 90 – 93 %.

</details>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🔬 Key Experiments

<table>
<tr>
<td width="50%" valign="top">

### 🌐 Hindi and Gujarati Cost About 2× the Tokens
The same sentence needs **8** tokens in English, **17** in Hindi and **18** in Gujarati. The tokenizer learned mostly from English, so Hindi and Gujarati words are cut into many small pieces. More tokens means a higher cost and less room in the context window.

</td>
<td width="50%" valign="top">

### 🛡️ Validate Even When JSON Mode Is On
JSON mode only promises valid JSON *text*. With OpenAI, **4 of 20** answers still failed our Pydantic check on the first try, and the retry loop fixed all four. The same 4 of 20 happened in two separate runs.

</td>
</tr>
<tr>
<td width="50%" valign="top">

### ⏱️ Fast Is Not the Same as Steady
Groq answered five tiny prompts in **0.35 – 0.65 s**. Gemini needed **1.3 – 10.7 s** for the same size of prompt. On free tiers, always keep a second provider ready.

</td>
<td width="50%" valign="top">

### 🔁 Back-Translation Hides Mistakes
English → Hindi → Gujarati → English came back with the right meaning every time, even when the Gujarati said "very good water" for "plenty of water". A native speaker is still needed.

</td>
</tr>
</table>

## 🏆 Which Provider for Which Job

<div align="center">

| Provider | Good for | Watch out for |
|:---|:---|:---|
| **OpenAI** `gpt-4o-mini` | The default: steady speed, cheapest on paid prices, Structured Outputs | No free tier; 20 % of structured answers needed one retry |
| **Groq** `gpt-oss-120b` | Fastest text answers on a free plan | Low free limits; text only (a vision model must be set separately) |
| **Gemini** `3.5-flash-lite` | Free tier with images, JSON and long inputs | Uneven speed; free-tier data may be used by Google |
| **Cloudflare** FLUX.1 schnell | Free story pictures | Needs an API token that can use Workers AI |

</div>

*One run per test: treat this as a starting point, not a rule.*

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 🧠 Glossary for Beginners

| Word | Plain meaning |
|:---|:---|
| **Provider** | The company that runs the model (OpenAI, Google, Groq) |
| **Token** | A small piece of text (part of a word). Models are billed and limited by tokens |
| **Stateless** | The model remembers nothing: we send the whole conversation again every time |
| **Streaming** | Receiving the answer piece by piece instead of all at once |
| **Latency** | How long we wait for an answer. *Time to first token* is the wait for the first piece |
| **JSON mode** | A setting that makes the model reply with valid JSON text |
| **Schema** | The exact shape the JSON must have (keys, types, ranges) |
| **Pydantic** | A Python library that checks data against a schema |
| **Retry loop** | If the answer is wrong, send the error back and ask again (maximum 3 attempts) |
| **Backoff** | Waiting a little longer after each failed try (1 s, 2 s, 4 s ...) |
| **Rate limit (429)** | The provider says "too many requests, slow down" |
| **Checkpoint** | A saved file of the chain's progress, so a stopped run can resume |
| **Placeholder** | A grey picture used when an image could not be made |
| **Vision model** | A model that can read pictures, sent to it as base64 text |
| **Ground truth** | The correct answer typed by a human, used to score the model |
| **Mock / demo mode** | A fake provider for trying the screens without a key |

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 📚 Documentation

| Doc | What is inside |
|:---|:---|
| [HOW_TO_RUN.md](HOW_TO_RUN.md) | Setup, keys, the 6 screenshots, GitHub commits, video checklist |
| [Notebook](notebooks/GenAI_PR2.ipynb) | All 10 tasks, step by step, with interpretations |
| [data/README.md](data/README.md) | The test data and invoices with ground truth |
| [experiments/README.md](experiments/README.md) | Result tables made by the notebook |
| [logs/README.md](logs/README.md) | The call log columns |
| [.env.example](.env.example) | Every setting you can put in `.env` |
| [tests/](tests/) | 3 test files that run without any key |

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 📂 Project Structure

```text
Multi-Provider-AI-Toolkit/
├── app/
│   ├── app.py              the Streamlit app (provider switcher + 5 tabs)
│   └── terminal_chat.py    terminal chatbot (history, trimming, streaming)
├── core/
│   ├── llm_client.py       chat() for OpenAI, Gemini, Groq and mock
│   ├── schemas.py          Pydantic models, parse_json, get_structured (retry loop)
│   └── mock_provider.py    fake provider for demo mode and tests
├── tools/                  one file per tool
│   ├── reply_tool.py       WhatsApp Reply Assistant
│   ├── json_tool.py        JSON Generator
│   ├── quiz_tool.py        Quiz Maker
│   ├── story_tool.py       Story Image Creator (chain)
│   ├── invoice_tool.py     Invoice Extractor
│   ├── vision_tool.py      Describer, Document Analyzer, compare images
│   └── text_tool.py        notes to JSON, sentiment, translation
├── samples/make_sample_data.py   makes the fake invoices, images and notes
├── notebooks/GenAI_PR2.ipynb     the 10 tasks
├── data/                   notes, test messages, images/, invoices/ + ground_truth.json
├── experiments/            CSV tables and charts made by the notebook
├── generated/              storybooks made by the app
├── logs/calls_log.csv      every API call
├── docs/                   assets/ (animated pictures), make_assets.py
├── screenshots/            6 app screenshots
├── tests/                  offline tests (no key needed)
├── requirements.txt  .env.example  .gitignore  HOW_TO_RUN.md
```

## 🧰 Command Cheat Sheet

| I want to... | Command |
|:---|:---|
| Install everything | `pip install -r requirements.txt` |
| Make the sample data | `python samples/make_sample_data.py` |
| Start the app | `streamlit run app/app.py` |
| Chat in the terminal | `python app/terminal_chat.py` |
| Run the experiments | `jupyter notebook notebooks/GenAI_PR2.ipynb` |
| Run the offline tests | `python tests/test_offline.py` · `python tests/test_fake_server.py` · `python tests/test_app.py` |
| Export the notebook for submission | `jupyter nbconvert --to html notebooks/GenAI_PR2.ipynb` |
| Redraw the animated pictures | `python docs/make_assets.py` |

<details>
<summary><b>📦 Requirements and tools used</b></summary>
<br>

```
streamlit
pydantic
python-dotenv
openai
google-genai
tiktoken
requests
pandas
pillow
matplotlib
jupyter
nbformat
```

| Tool | Used For |
|:---|:---|
| Python 3.9+ / Jupyter Notebook | Development environment and experiments |
| `openai` package | One client for OpenAI, Groq and Gemini (their OpenAI-compatible addresses) |
| `google-genai` | Gemini's own JSON mode with a schema (Task 4) |
| Pydantic | Schemas, validation and the invoice maths check |
| Streamlit | The five-tab app and `st.write_stream` |
| tiktoken | Counting tokens (Task 1) |
| Cloudflare Workers AI | Story pictures with FLUX.1 schnell |
| pandas, Matplotlib, Pillow | Tables, charts and the sample images |
</details>

<details>
<summary><b>🔌 Providers and models</b></summary>
<br>

| Provider | Model | Role | Price per 1M tokens (in / out) |
|:---|:---|:---|:---:|
| **OpenAI** (default) | `gpt-4o-mini` | Text, JSON, vision | $0.15 / $0.60 |
| **Gemini** | `gemini-3.5-flash-lite` | Text, JSON, vision | $0.30 / $2.50 (free tier available) |
| **Groq** | `openai/gpt-oss-120b` | Text and JSON | $0.33 / $0.71 (free plan available) |
| **Groq vision** | `qwen/qwen3.6-27b` | Images only | see Groq pricing |
| **Cloudflare** | `@cf/black-forest-labs/flux-1-schnell` | Image generation | free daily allocation |

Model IDs and prices were checked on **2026-12-20** and are kept in `.env`, because models are retired and re-priced often. The default provider is chosen by `DEFAULT_PROVIDER` in `.env`. All test data is made-up or fake: no real chats, invoices or personal data are typed into the app.
</details>

<details>
<summary><b>🗒️ Evidence map (where to find each marking item)</b></summary>
<br>

| Criterion | Evidence |
|:---|:---|
| A1 Keys, tokens, chat client | `.gitignore`, `.env.example`, `core/llm_client.py`, notebook Tasks 1 – 3, `experiments/token_study.csv` |
| A2 Structured output | `core/schemas.py`, `experiments/json_modes.csv`, `experiments/retry_stats.csv` |
| A3 Prompt templates | `tools/reply_tool.py`, `tools/text_tool.py`, `experiments/sentiment.csv`, `experiments/translation_ratings.csv` |
| A4 Reply, JSON and Quiz tools | `tools/reply_tool.py`, `json_tool.py`, `quiz_tool.py`, `experiments/quiz_groundedness.csv` |
| A5 Image chain | `tools/story_tool.py`, `generated/*/checkpoint.json`, `storybook.html`, `chain_errors.log` |
| A6 Vision and invoices | `tools/vision_tool.py`, `tools/invoice_tool.py`, `experiments/invoice_accuracy.csv` |
| A7 Integrated app | `app/app.py`, `logs/calls_log.csv`, `experiments/provider_log_summary.csv` |
| B1 to B3 Video | Video Walkthrough section above |
| C1 to C3 Repo, README, commits | this repository and its Git history |
</details>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## ❓ FAQ

<details>
<summary><b>Do I have to pay for anything?</b></summary>

The default provider (OpenAI's API) needs a small prepaid balance. Everything else can be free: set `DEFAULT_PROVIDER=gemini` or `groq` in `.env` and use their free keys. If a service asks you to pay and you do not want to, write "not accessible" and move on.
</details>

<details>
<summary><b>Why is OpenAI the default?</b></summary>

In the tests it was steady (about 1.4 s), the cheapest on paid prices, and it handled every task including images and JSON. Gemini and Groq stay in the switcher and in the comparison experiments.
</details>

<details>
<summary><b>How do I change the default provider or a model?</b></summary>

Edit `DEFAULT_PROVIDER` and the `*_MODEL` lines in `.env`, then restart the app or the notebook kernel. Check each provider's model list first, because older models are retired.
</details>

<details>
<summary><b>Why do my numbers differ from the tables above?</b></summary>

Language models and free tiers are not perfectly repeatable. Speed especially changes with the time of day. Your own run is the one to report.
</details>

<details>
<summary><b>Why does Gujarati cost more than English?</b></summary>

Tokenizers learn their pieces from training text, which is mostly English. English words are often one token, while Hindi and Gujarati words are cut into many small pieces. The same sentence used 8 tokens in English, 17 in Hindi and 18 in Gujarati.
</details>

<details>
<summary><b>Where are my API keys stored?</b></summary>

Only in your local `.env` file, which `.gitignore` keeps out of Git. The code never prints a key. Before pushing, search the whole folder for the first characters of each key.
</details>

<details>
<summary><b>How do I change the animated top bar?</b></summary>

The top bar is the picture `docs/assets/title_bar.svg`, drawn by the function `title_bar()` in `docs/make_assets.py`. Edit the title, tagline or colours there, run `python docs/make_assets.py`, and commit the new SVG.
</details>

## 🔧 Troubleshooting

<details>
<summary><b>The notebook says Providers found: ['mock']</b></summary>

No key was loaded, so the fake provider is used and **every result is fake**. Put your `.env` file in the project folder (next to `README.md`), check that its name is `.env` and not `.env.txt`, add `OPENAI_API_KEY=...`, and restart the kernel.
</details>

<details>
<summary><b>429 Rate limit, or "Retrying in 2 seconds"</b></summary>

The free tier is busy or its limit was reached. The client waits 2 s and then 4 s and tries again. If it still fails, wait a minute, use a pause between calls, or switch provider.
</details>

<details>
<summary><b>Cloudflare returns 401 Unauthorized</b></summary>

The token or the account ID is wrong. Create the token from the **Workers AI** template, copy the **Account ID** from the dashboard, put both in `.env`, and restart.
</details>

<details>
<summary><b>Groq says "the model does not exist" for images</b></summary>

The old vision model was retired. Set `GROQ_VISION_MODEL` in `.env` to a current vision model from Groq's docs (for example `qwen/qwen3.6-27b`). `openai/gpt-oss-120b` cannot read images.
</details>

<details>
<summary><b>"tiktoken not available"</b></summary>

Run `pip install tiktoken`, restart the kernel and run Task 1 again. tiktoken needs internet the first time it runs.
</details>

<details>
<summary><b>PowerShell says "running scripts is disabled"</b></summary>

Run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` and activate the venv again, or use the normal Command Prompt.
</details>

<details>
<summary><b>The folder name has an & in it and the terminal breaks</b></summary>

Put the path in quotes (`cd "D:\R&W\GenAI\PR. 2\Multi-Provider-AI-Toolkit"`) or rename the folder to remove the `&`.
</details>

<p align="center"><img src="docs/assets/divider.svg" alt="" width="100%"></p>

## 👤 Author

<div align="center">

### **Ayush Isamaliya**
*Generative AI · APIs · Structured Output · Python · Streamlit*

[![GitHub](https://img.shields.io/badge/GitHuB-181717?style=for-the-badge&logo=github&logoColor=white)](https://github.com/isamaliya16/)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/ayush-isamaliya-686533312/)

</div>

<div align="center"><sub>Made with ❤️ | Generative AI PR-2 | Multi-Provider AI Toolkit: Providers, Structured Output, Vision and an Integrated App</sub></div>
