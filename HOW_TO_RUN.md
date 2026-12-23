# How to run this project (step by step)

**Folder idea:** the code is split into folders - `core/` (engine), `tools/` (the 5 tools), `app/` (what you run), `samples/` (fake data), `notebooks/` (experiments). Each code folder has an `__init__.py` file. Always run commands from the **project folder** (the one that contains `README.md`).

Follow the steps in order. Every command is typed in a terminal opened **inside the project folder**.
Commands are for Windows; Mac/Linux differences are shown in brackets.

## Step 1 - Create a virtual environment
```
python -m venv venv
venv\Scripts\activate          (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## Step 2 - Try the app in demo mode (no keys needed)
```
python samples/make_sample_data.py     (creates fake invoices, sample images and notes in data/)
streamlit run app/app.py
```
Choose **mock** in the sidebar. All five tabs work with fake answers, so you can learn how the app behaves
before using your free quota.

## Step 3 - Get your keys
**OpenAI (ChatGPT's API) is the default** provider. Gemini and Groq are only for comparison tasks and can be left out while you build.

| Key | Where |
|---|---|
| `GEMINI_API_KEY` | Google AI Studio (aistudio.google.com) -> Get API key |
| `GROQ_API_KEY` | console.groq.com -> API Keys |
| `CLOUDFLARE_ACCOUNT_ID`, `CLOUDFLARE_API_TOKEN` | free Cloudflare account -> Workers AI -> create an API token that can use Workers AI |
| `OPENAI_API_KEY` | **main provider.** platform.openai.com -> API keys (this is the API, not your ChatGPT chat login; it needs a small prepaid balance) |

Then:
```
copy .env.example .env         (Mac/Linux: cp .env.example .env)
```
Open `.env` and paste your keys. Copy the **current model IDs** and **prices** from each provider's docs and write the date you checked.
Avoid adding quotes or leading/trailing spaces around keys. Never share `.env` and never commit it (`.gitignore` already blocks it).

## Step 4 - Run the app with real providers
```
streamlit run app/app.py
```
OpenAI is selected first in the sidebar; switch to Gemini or Groq to compare. Try every tab. Every call shows tokens, latency and cost, and is saved in `logs/calls_log.csv`.
Common messages: *Bad API key* (check `.env`), *Rate limit* (wait a minute or switch provider), *failed validation* (the AI answer broke the rules after 3 tries).

## Step 5 - Run the notebook
```
jupyter notebook notebooks/GenAI_PR2.ipynb
```
Use **Kernel > Restart & Run All**. Tables are saved in `experiments/`. Then complete every cell marked **✍️ Your turn**
(your own explanations, ratings, translation ratings from a native speaker, the 3 public invoices and their ground truth).
When finished: **File > Download as > HTML**.

Terminal chatbot (optional): `python app/terminal_chat.py`

## Step 6 - Self-check (optional, no keys needed)
```
python tests/test_offline.py
python tests/test_fake_server.py
python tests/test_app.py
```

## Step 7 - Screenshots (6) - save in `screenshots/`
1. OpenAI Platform tour (API keys / pricing / usage pages) 2. Provider switcher in the sidebar
3. Reply Assistant result 4. Quiz Maker with score 5. Storybook from the Story Image Creator 6. Invoice Extractor table + flagged invoice
(plus the notebook token table and the call-log analysis if you like).

## Step 8 - GitHub (3+ meaningful commits)
```
git init
git add .gitignore .env.example requirements.txt core
git commit -m "Add API client, schemas and settings"
git add tools app samples data
git commit -m "Add the five tools and the Streamlit app"
git add notebooks experiments README.md HOW_TO_RUN.md screenshots logs tests
git commit -m "Add notebook, results, README and screenshots"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Multi-Provider-AI-Toolkit.git
git push -u origin main
```
**Before pushing:** search the whole repo for your key text. A committed key = 0 marks for the repo part.

## Step 9 - Video (5-10 min)
Face visible (picture-in-picture) the whole time, clear audio, keys never on screen (hide `.env`!).
Show live: provider switch, quiz maker, story chain, invoice extraction. Explain in your own words: tokens and cost (why Gujarati costs more),
stateless chat, JSON mode vs schema and why you still validate, the Pydantic retry loop, API chaining and your failure handling,
how vision models receive images, invoice results and failures, and your provider pick.
Name it `GenAI_PR2_YourName_GRID.mp4` and put the Drive/YouTube (unlisted) link in the README.
