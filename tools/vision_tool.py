"""
vision_tool.py - Image Describer, Document Analyzer and image comparison (Task 9).
"""

from core import llm_client


DETAIL_PROMPTS = {
    "short": "Describe this image in ONE sentence.",
    "medium": "Describe this image in 3-4 sentences.",
    "detailed": "Describe this image in detail: objects, colours, text, layout and mood.",
    "alt_text": "Write alt text for this image (max 125 characters) for a blind user.",
}


def describe_image(provider, image_bytes, mime, level="short"):
    messages = llm_client.make_image_message("[task: describe]\n" + DETAIL_PROMPTS[level], [(image_bytes, mime)])
    return llm_client.chat(provider, messages, task="image_describer")


def analyze_document(provider, image_bytes, mime):
    prompt = ("[task: describe]\nThis is a photo of a ticket, menu or marksheet. "
              "List the key facts, then write 3 useful questions a person might ask about it.")
    messages = llm_client.make_image_message(prompt, [(image_bytes, mime)])
    return llm_client.chat(provider, messages, task="document_analyzer")


def compare_images(provider, images, question="What is similar and what is different?"):
    messages = llm_client.make_image_message("[task: describe]\n" + question, images)
    return llm_client.chat(provider, messages, task="compare_images")


def guess_mime(filename):
    return "image/jpeg" if filename.lower().endswith((".jpg", ".jpeg")) else "image/png"
