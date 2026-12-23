"""
samples/make_sample_data.py
-------------------
Run this once:   python samples/make_sample_data.py

It creates (all with FAKE data):
  data/invoices/invoice_1.png ... invoice_3.png   + data/invoices/ground_truth.json
  data/images/sample_chart.png, sample_menu.png, sample_ticket.png
  data/test_messages.csv        (10 made-up chat messages for the Reply Assistant)
  data/notes_sample.txt         (sample study notes for the Quiz Maker)

For the invoice task you ALSO need 3 public sample invoice templates.
Download them yourself, save them as invoice_4.png, invoice_5.png, invoice_6.png
in data/invoices/ and type their ground truth into ground_truth.json by hand.
"""

import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # the project folder

# The "truth" for each fake invoice. The picture is drawn from these numbers.
FAKE_INVOICES = [
    {"file": "invoice_1.png", "truth": {
        "vendor": "Sunrise Stationery Pvt Ltd", "invoice_number": "INV-2026-001",
        "date": "2026-11-05", "currency": "INR",
        "line_items": [
            {"description": "Notebook A4", "quantity": 10, "unit_price": 45.0, "amount": 450.0},
            {"description": "Gel Pen Box", "quantity": 5, "unit_price": 120.0, "amount": 600.0},
            {"description": "Sticky Notes", "quantity": 4, "unit_price": 60.0, "amount": 240.0}],
        "subtotal": 1290.0, "tax": 232.2, "total": 1522.2}},
    {"file": "invoice_2.png", "truth": {
        "vendor": "GreenLeaf Cafe", "invoice_number": "GL-4821",
        "date": "2026-10-18", "currency": "INR",
        "line_items": [
            {"description": "Cappuccino", "quantity": 3, "unit_price": 150.0, "amount": 450.0},
            {"description": "Veg Sandwich", "quantity": 2, "unit_price": 180.0, "amount": 360.0},
            {"description": "Brownie", "quantity": 2, "unit_price": 120.0, "amount": 240.0}],
        "subtotal": 1050.0, "tax": 52.5, "total": 1102.5}},
    {"file": "invoice_3.png", "truth": {
        "vendor": "TechNest Computers", "invoice_number": "TN/778",
        "date": "2026-09-30", "currency": "USD",
        "line_items": [
            {"description": "USB Keyboard", "quantity": 2, "unit_price": 15.5, "amount": 31.0},
            {"description": "Optical Mouse", "quantity": 2, "unit_price": 9.25, "amount": 18.5},
            {"description": "HDMI Cable", "quantity": 3, "unit_price": 6.0, "amount": 18.0}],
        "subtotal": 67.5, "tax": 5.4, "total": 72.9}},
]

TEST_MESSAGES = [
    "Hey! Are we still meeting for lunch tomorrow?",
    "Bro, I forgot my charger at your place. Can you bring it?",
    "I am so sorry, I will be 20 minutes late.",
    "Kal exam hai, notes bhej do please",
    "Congratulations on your new job! So proud of you!",
    "Why did you not reply to my message yesterday?",
    "Can you send me the project file by tonight?",
    "Happy birthday! Party at 7 pm, do not be late :)",
    "Mausi ki tabiyat theek nahi hai, mummy hospital gayi hain",
    "The wifi is down again. Please call the technician.",
]

SAMPLE_NOTES = """Machine learning is a way of teaching computers to find patterns in data instead of writing every rule by hand. There are three main types of machine learning: supervised learning, unsupervised learning and reinforcement learning.

In supervised learning the data has labels. For example, a set of emails marked as spam or not spam. The model learns the link between the email text and the label, and then it can predict the label of a new email.

In unsupervised learning the data has no labels. The model looks for hidden groups by itself. A common example is clustering customers into groups that behave in a similar way.

Reinforcement learning is different. An agent takes actions in an environment and gets rewards or penalties. Over time it learns which actions give the highest reward. Game playing programs and robots often use this idea.

To check how good a model is, we split the data into a training set and a test set. The model learns from the training set, and we measure its accuracy on the test set that it has never seen. If a model scores very high on training data but low on test data, it is overfitting, which means it memorised the examples instead of learning the general pattern.

Good features are very important. Features are the input columns that the model uses. Cleaning the data, removing duplicates and filling missing values usually improves the results more than changing the algorithm. A simple model with clean data often beats a complex model with messy data.
"""


def get_font(size, bold=False):
    """Use the font that comes with matplotlib; fall back to Pillow's default."""
    try:
        import matplotlib
        name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
        return ImageFont.truetype(os.path.join(matplotlib.get_data_path(), "fonts", "ttf", name), size)
    except Exception:
        return ImageFont.load_default()


def draw_invoice(truth, path):
    image = Image.new("RGB", (800, 900), "white")
    draw = ImageDraw.Draw(image)
    draw.text((40, 30), truth["vendor"], fill="black", font=get_font(34, True))
    draw.text((40, 90), "TAX INVOICE", fill="gray", font=get_font(22))
    draw.text((40, 140), f"Invoice No: {truth['invoice_number']}", fill="black", font=get_font(22))
    draw.text((40, 175), f"Date: {truth['date']}", fill="black", font=get_font(22))
    draw.text((40, 210), f"Currency: {truth['currency']}", fill="black", font=get_font(22))
    draw.line((40, 260, 760, 260), fill="black", width=2)
    y = 275
    for col, x in [("Item", 40), ("Qty", 400), ("Price", 500), ("Amount", 640)]:
        draw.text((x, y), col, fill="black", font=get_font(20, True))
    y += 45
    for item in truth["line_items"]:
        draw.text((40, y), item["description"], fill="black", font=get_font(20))
        draw.text((400, y), f"{item['quantity']:g}", fill="black", font=get_font(20))
        draw.text((500, y), f"{item['unit_price']:.2f}", fill="black", font=get_font(20))
        draw.text((640, y), f"{item['amount']:.2f}", fill="black", font=get_font(20))
        y += 40
    draw.line((40, y + 10, 760, y + 10), fill="black", width=2)
    y += 35
    for label, value in [("Subtotal", truth["subtotal"]), ("Tax", truth["tax"]), ("TOTAL", truth["total"])]:
        draw.text((440, y), label, fill="black", font=get_font(22, label == "TOTAL"))
        draw.text((640, y), f"{value:.2f}", fill="black", font=get_font(22, label == "TOTAL"))
        y += 40
    image.save(path)


def draw_text_card(lines, path, title):
    image = Image.new("RGB", (700, 120 + 40 * len(lines)), "#FFF8E7")
    draw = ImageDraw.Draw(image)
    draw.text((30, 25), title, fill="#8B0000", font=get_font(30, True))
    y = 90
    for line in lines:
        draw.text((30, y), line, fill="black", font=get_font(22))
        y += 40
    image.save(path)


def make_chart(path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    months = ["Jul", "Aug", "Sep", "Oct", "Nov"]
    sales = [120, 150, 170, 160, 210]
    plt.figure(figsize=(6, 4))
    plt.bar(months, sales, color="#D62828")
    plt.title("Monthly sales (made-up data)")
    plt.ylabel("Units sold")
    plt.tight_layout()
    plt.savefig(path)
    plt.close()


def main():
    os.makedirs(os.path.join(HERE, "data", "invoices"), exist_ok=True)
    os.makedirs(os.path.join(HERE, "data", "images"), exist_ok=True)

    truth_all = {}
    for invoice in FAKE_INVOICES:
        draw_invoice(invoice["truth"], os.path.join(HERE, "data", "invoices", invoice["file"]))
        truth_all[invoice["file"]] = invoice["truth"]
    truth_path = os.path.join(HERE, "data", "invoices", "ground_truth.json")
    if not os.path.exists(truth_path):          # never overwrite the truth you typed by hand
        with open(truth_path, "w", encoding="utf-8") as f:
            json.dump(truth_all, f, indent=2)

    images = os.path.join(HERE, "data", "images")
    make_chart(os.path.join(images, "sample_chart.png"))
    draw_text_card(["Masala Dosa ........ Rs 90", "Paneer Sandwich .... Rs 120",
                    "Cold Coffee ........ Rs 80", "Gulab Jamun ........ Rs 60"],
                   os.path.join(images, "sample_menu.png"), "Cafe Sunrise - Menu")
    draw_text_card(["Event: Tech Fest 2026", "Date: 12 January 2027", "Seat: B-14   Gate: 3",
                    "Price: Rs 250"], os.path.join(images, "sample_ticket.png"), "ENTRY TICKET")

    with open(os.path.join(HERE, "data", "test_messages.csv"), "w", encoding="utf-8") as f:
        f.write("message\n")
        for message in TEST_MESSAGES:
            f.write('"' + message.replace('"', "'") + '"\n')
    with open(os.path.join(HERE, "data", "notes_sample.txt"), "w", encoding="utf-8") as f:
        f.write(SAMPLE_NOTES)
    print("Sample data created in the data/ folder.")


if __name__ == "__main__":
    main()
