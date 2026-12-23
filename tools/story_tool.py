"""
story_tool.py - Tool 4: Story Image Creator (a chain of steps).
idea + style -> story JSON -> image prompts -> images -> storybook page.
It retries with backoff, saves a checkpoint, and uses a placeholder if an image fails.
"""

import base64
import io
import json
import os
import time

import requests
from PIL import Image, ImageDraw, ImageFont

from core import llm_client
from core.schemas import ImagePrompts, Story
from tools.helpers import ask


def with_retry(function, tries=3, wait=1.0):
    """Call function(). If it fails, wait (1s, 2s, 4s ...) and try again - this is 'backoff'."""
    last_error = None
    for attempt in range(tries):
        try:
            return function()
        except Exception as error:
            last_error = error
            if attempt < tries - 1:
                time.sleep(wait * (2 ** attempt))
    raise last_error


def png_bytes(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def cloudflare_image(prompt):
    """
    Make an image with Cloudflare Workers AI (FLUX.1 schnell, free daily allocation).
    NOTE: the request format can change - check the current Cloudflare docs if this fails.
    """
    account = os.getenv("CLOUDFLARE_ACCOUNT_ID")
    token = os.getenv("CLOUDFLARE_API_TOKEN")
    if not account or not token:
        raise llm_client.FriendlyError("Add CLOUDFLARE_ACCOUNT_ID and CLOUDFLARE_API_TOKEN to .env")
    url = f"https://api.cloudflare.com/client/v4/accounts/{account}/ai/run/@cf/black-forest-labs/flux-1-schnell"
    response = requests.post(url, headers={"Authorization": f"Bearer {token}"},
                             json={"prompt": prompt, "steps": 4}, timeout=90)
    response.raise_for_status()
    if response.headers.get("content-type", "").startswith("image/"):
        return response.content                      # some versions return the raw image
    return base64.b64decode(response.json()["result"]["image"])


def draw_picture(text, background, small_text=""):
    image = Image.new("RGB", (512, 512), background)
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    try:
        from samples.make_sample_data import get_font
        font = get_font(24, True)
    except Exception:
        pass
    words, lines, line = text.split(), [], ""
    for word in words:
        if len(line + word) > 24:
            lines.append(line)
            line = ""
        line += word + " "
    lines.append(line)
    y = 180
    for line in lines[:5]:
        draw.text((30, y), line, fill="black", font=font)
        y += 34
    if small_text:
        draw.text((30, 460), small_text, fill="#8B0000", font=font)
    return png_bytes(image)


def mock_image(prompt, number):
    colours = ["#FFE5E5", "#E5F0FF", "#E8F7E8", "#FFF4D6"]
    return draw_picture(prompt[:90], colours[number % 4], f"mock image {number + 1}")


def placeholder_image(number):
    return draw_picture("Image could not be created", "#DDDDDD", f"placeholder {number + 1}")


def build_storybook(story, image_files, folder):
    """Write storybook.html (light colours) that shows each scene with its picture."""
    parts = ["<html><head><meta charset='utf-8'><title>%s</title>" % story["title"],
             "<style>body{font-family:Georgia,serif;background:#FFFDF8;color:#222;max-width:760px;margin:auto;padding:20px}",
             "h1{color:#D62828}.page{border:1px solid #F0D9D9;border-radius:10px;padding:16px;margin:20px 0;background:#fff}",
             "img{width:100%;max-width:512px;border-radius:8px}</style></head><body>",
             "<h1>%s</h1>" % story["title"]]
    for scene, image_file in zip(story["scenes"], image_files):
        parts.append("<div class='page'><h2>%s</h2><img src='%s'><p>%s</p></div>"
                     % (scene["title"], image_file, scene["text"]))
    parts.append("</body></html>")
    path = os.path.join(folder, "storybook.html")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    return path


def save_checkpoint(folder, checkpoint):
    with open(os.path.join(folder, "checkpoint.json"), "w", encoding="utf-8") as f:
        json.dump(checkpoint, f, indent=2)


def log_chain_error(folder, message):
    with open(os.path.join(folder, "chain_errors.log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S") + "  " + message + "\n")


def run_story_chain(provider, idea, style, folder, update=None, wait=1.0, image_function=None):
    """
    Run the whole chain. Saves progress in folder/checkpoint.json, so if it stops
    in the middle, running it again with the same idea + style RESUMES where it stopped.

    update(step, status, message) is called so the app can show progress.
    image_function(prompt, number) -> PNG bytes. Default: Cloudflare (or fake images for mock).
    """
    os.makedirs(folder, exist_ok=True)
    say = update or (lambda step, status, message: None)

    if image_function is None:
        if provider == "mock":
            image_function = lambda prompt, number: mock_image(prompt, number)
        else:
            image_function = lambda prompt, number: cloudflare_image(prompt)

    # Load an old checkpoint if it is for the same idea and style.
    checkpoint = {"idea": idea, "style": style, "provider": provider, "steps": {}, "images": [], "tokens": 0, "cost": 0.0}
    checkpoint_path = os.path.join(folder, "checkpoint.json")
    if os.path.exists(checkpoint_path):
        with open(checkpoint_path, encoding="utf-8") as f:
            old = json.load(f)
        if old.get("idea") == idea and old.get("style") == style and old.get("provider") == provider:
            checkpoint = old

    # ---- Step 1: story JSON ----
    if checkpoint["steps"].get("story") != "done":
        say("story", "running", "Writing the story...")
        system = "[task: story]\nYou write short children's stories with 3 or 4 scenes."
        user = f"Idea: {idea}\nStyle: {style}\nGive a character_description (looks, clothes, colours)."
        result = with_retry(lambda: _must_succeed(ask(Story, system, user, provider, "story")), 2, wait)
        checkpoint["story"] = result.data.model_dump()
        checkpoint["steps"]["story"] = "done"
        checkpoint["tokens"] += result.input_tokens + result.output_tokens
        checkpoint["cost"] += result.cost
        save_checkpoint(folder, checkpoint)
        say("story", "done", "Story ready")
    else:
        say("story", "done", "Story loaded from checkpoint")
    story = checkpoint["story"]

    # ---- Step 2: image prompts (same character description in every prompt) ----
    if checkpoint["steps"].get("prompts") != "done":
        say("prompts", "running", "Writing image prompts...")
        scenes_text = "\n".join(f"{i + 1}. {s['title']}: {s['text']}" for i, s in enumerate(story["scenes"]))
        system = "[task: image_prompts]\nYou write one short image prompt for each story scene."
        user = (f"Character: {story['character_description']}\nStyle: {style}\n"
                f"Number of scenes: {len(story['scenes'])}\nScenes:\n{scenes_text}")
        result = with_retry(lambda: _must_succeed(ask(ImagePrompts, system, user, provider, "image_prompts")), 2, wait)
        prompts = result.data.prompts[: len(story["scenes"])]
        # Make sure the character description is really in every prompt.
        prompts = [p if story["character_description"] in p else
                   f"{story['character_description']}. {p}. Style: {style}" for p in prompts]
        checkpoint["prompts"] = prompts
        checkpoint["steps"]["prompts"] = "done"
        checkpoint["tokens"] += result.input_tokens + result.output_tokens
        checkpoint["cost"] += result.cost
        save_checkpoint(folder, checkpoint)
        say("prompts", "done", "Prompts ready")
    else:
        say("prompts", "done", "Prompts loaded from checkpoint")

    # ---- Step 3: images (one by one, with retry; placeholder if it still fails) ----
    done_images = {item["number"]: item for item in checkpoint["images"]}
    for number, prompt in enumerate(checkpoint["prompts"]):
        if number in done_images and done_images[number]["status"] == "ok":
            continue
        say("images", "running", f"Making image {number + 1} of {len(checkpoint['prompts'])}...")
        filename = f"scene_{number + 1}.png"
        try:
            data = with_retry(lambda: image_function(prompt, number), 3, wait)
            status = "ok"
        except Exception as error:
            data = placeholder_image(number)
            status = "placeholder"
            log_chain_error(folder, f"Image {number + 1} failed: {error}")
            say("images", "warning", f"Image {number + 1} failed - placeholder used")
        with open(os.path.join(folder, filename), "wb") as f:
            f.write(data)
        done_images[number] = {"number": number, "file": filename, "status": status}
        checkpoint["images"] = [done_images[k] for k in sorted(done_images)]
        save_checkpoint(folder, checkpoint)
    checkpoint["steps"]["images"] = "done"
    say("images", "done", "Images finished")

    # ---- Step 4: storybook page ----
    say("storybook", "running", "Building the storybook page...")
    files = [item["file"] for item in checkpoint["images"]]
    checkpoint["storybook"] = build_storybook(story, files, folder)
    checkpoint["steps"]["storybook"] = "done"
    save_checkpoint(folder, checkpoint)
    say("storybook", "done", "Storybook ready")
    return checkpoint


def _must_succeed(result):
    if not result.success:
        raise ValueError("The AI answer was still invalid after retries: " + result.error)
    return result
