# Multi-Provider AI Toolkit

One Streamlit app with a **provider switcher** (Gemini / Groq / optional OpenAI) and five tools whose answers are **validated** before you see them.

Generative AI PR 2 - Chapter 2: APIs, Structured Outputs and Multimodal AI
Author: **YOUR NAME** (GRID: YOUR_GRID)  |  Video: **PASTE LINK HERE**

## The five tools
| Tab | What it does |
|---|---|
| Reply Assistant | Message + relationship + tone + language + length -> 3 reply options and the sentiment of the incoming message |
| JSON Generator | Describe a dataset and a row count -> validated, downloadable JSON array |
| Quiz Maker | 200-800 words of notes -> N multiple-choice questions with scoring |
| Story Image Creator | Idea + style -> story -> image prompts -> images (Cloudflare FLUX.1 schnell) -> storybook page, with retries and checkpoints |
| Invoice Extractor | Invoice picture -> validated data (lines add up, subtotal + tax = total) -> CSV; failures flagged for human review |

## Project structure
Every code folder is a Python **package** (it has an `__init__.py` file that explains the folder). Every data folder has a `README.md`.
```
Multi-Provider-AI-Toolkit/
├── README.md  HOW_TO_RUN.md  requirements.txt  .env.example  .gitignore
├── app/                    the things you RUN
│   ├── __init__.py
│   ├── app.py              Streamlit app (sidebar switcher + 5 tabs)
│   └── terminal_chat.py    terminal chatbot (history, trimming, streaming)
├── core/                   the ENGINE
│   ├── __init__.py
│   ├── llm_client.py       chat(provider, messages, stream, **params) for Gemini / Groq / OpenAI / mock
│   ├── schemas.py          Pydantic models + parse_json + get_structured (retry loop)
│   └── mock_provider.py    fake provider for demo mode and tests
├── tools/                  one file per TOOL
│   ├── __init__.py
│   ├── reply_tool.py       Tool 1  WhatsApp Reply Assistant
│   ├── json_tool.py        Tool 2  JSON Generator
│   ├── quiz_tool.py        Tool 3  Notes Quiz Maker
│   ├── story_tool.py       Tool 4  Story Image Creator (chain)
│   ├── invoice_tool.py     Tool 5  Invoice Extractor
│   ├── vision_tool.py      Image Describer, Document Analyzer, compare images
│   ├── text_tool.py        notes to JSON, sentiment, translation
│   └── helpers.py          small shared helper
├── samples/                makes FAKE sample data
│   ├── __init__.py
│   └── make_sample_data.py
├── notebooks/
│   └── GenAI_PR2.ipynb     experiments for Tasks 1-10 (step by step)
├── data/                   notes, test messages, images/, invoices/ (+ ground_truth.json)
├── experiments/            CSV tables and charts made by the notebook
├── generated/              storybooks made by the app
├── logs/
│   └── calls_log.csv       every API call: provider, model, tokens, latency, cost, success, retries
├── screenshots/            your 6 screenshots
├── video/                  notes about your video (do not upload the video here)
└── tests/                  offline tests (no keys needed)
```

## Setup (free path)
Full beginner steps are in **HOW_TO_RUN.md**. Short version:
```
python -m venv venv && venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env      # then add your keys
python samples/make_sample_data.py
streamlit run app/app.py
```
**Default provider: OpenAI** (`DEFAULT_PROVIDER=openai` in `.env`). Every tool and every single-model step uses it. **Gemini and Groq** are used only in the comparison tasks and in the sidebar switcher. To run completely free, set `DEFAULT_PROVIDER=gemini` and add a free Gemini key.

**Model IDs used** (checked on DD-MM-YYYY):
| Provider | Text model | Vision model |
|---|---|---|
| OpenAI (default) | `FILL` | `FILL` |
| Gemini | `FILL` | `FILL` |
| Groq | `FILL` | `FILL` |
| Cloudflare | `@cf/black-forest-labs/flux-1-schnell` | - |

## How it works (short)
- **One client for all providers.** Gemini and Groq offer an OpenAI-compatible address, so the `openai` package talks to all of them; only `base_url`, key and model change.
- **Validate everything.** JSON mode only guarantees valid JSON *text*. Pydantic checks keys, types, ranges and the invoice maths. If the answer is wrong, `get_structured()` sends the error back to the model and retries (max 3 attempts).
- **Chains fail safely.** The story chain validates each step, retries with backoff, saves `checkpoint.json` so it can resume, and uses a placeholder image (with a log line) if an image fails.
- **Every call is logged** to `logs/calls_log.csv`, and the app shows tokens, latency and an estimated cost under each result.

## Results (fill from `experiments/` after running the notebook)
**Token study** (`token_study.csv`)
| Text | Characters | Tokens (tiktoken) | Chars per token | Provider-reported |
|---|---|---|---|---|
| English | | | | |
| Hindi | | | | |
| Gujarati | | | | |
| Code | | | | |
| Emoji | | | | |

**JSON reliability, 20 runs each** (`json_modes.csv`)
| Provider | Mode | Parse success % | Schema-valid % |
|---|---|---|---|
| | prompt-only | | |
| | JSON mode | | |
| | Gemini native schema | | |

**Pydantic retries, 20 real calls** (`retry_stats.csv`)
| Provider | Attempt 1 | Attempt 2 | Attempt 3 | Failed |
|---|---|---|---|---|
| | | | | |

**Invoice accuracy on 6 invoices** (`invoice_accuracy.csv`)
| Invoice | Field accuracy % | Wrong fields |
|---|---|---|
| | | |

**Provider log summary** (`provider_log_summary.csv`)
| Provider | Avg latency (s) | Total cost ($) | Valid-JSON rate |
|---|---|---|---|
| | | | |

Fastest: ... | Cheapest: ... | Most valid JSON: ...

## Screenshots
Add your 6 screenshots from `screenshots/` here, for example `![Provider switcher](screenshots/01_switcher.png)`.

## Limits and honesty
Write 3-4 lines: hallucination risk (the Quiz Maker and invoice reader can be wrong), privacy (free tiers may use your data, so only made-up data was used), and what would need an agent (name only).

## AI-use declaration
I used an AI assistant to help generate the starting code and structure of this project. I ran and tested the code with my own API keys, wrote the explanations in my own words, created the ratings and ground truth myself, and I understand how every part works.
*(Edit this so it is true for you.)*

## Video
Link: **PASTE LINK HERE** (file name: `GenAI_PR2_YourName_GRID.mp4`)
