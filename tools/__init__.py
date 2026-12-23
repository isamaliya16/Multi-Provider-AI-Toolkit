"""
tools package - the real work of each tool.

  reply_tool.py    Tool 1  WhatsApp Reply Assistant
  json_tool.py     Tool 2  JSON Generator
  quiz_tool.py     Tool 3  Notes Quiz Maker
  story_tool.py    Tool 4  Story Image Creator
  invoice_tool.py  Tool 5  Invoice Extractor
  vision_tool.py   Image Describer, Document Analyzer, image comparison
  text_tool.py     notes to JSON, sentiment, translation
  helpers.py       small shared helper

app/app.py shows buttons and results; the logic lives here.
"""

from tools.reply_tool import REPLY_SYSTEM, REPLY_TEMPLATE, reply_assistant
from tools.json_tool import json_generator
from tools.quiz_tool import count_words, quiz_maker
from tools.story_tool import with_retry, png_bytes, cloudflare_image, draw_picture, mock_image, placeholder_image, build_storybook, save_checkpoint, log_chain_error, run_story_chain
from tools.invoice_tool import INVOICE_SYSTEM, extract_invoice, compare_invoice, invoice_rows
from tools.vision_tool import DETAIL_PROMPTS, describe_image, analyze_document, compare_images, guess_mime
from tools.text_tool import summarize_notes, analyze_sentiment, translate
from tools.helpers import ask
