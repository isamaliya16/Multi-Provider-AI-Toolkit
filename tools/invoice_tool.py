"""
invoice_tool.py - Tool 5: Invoice Extractor (vision + Pydantic checks + accuracy).
"""

from core import llm_client
from core.schemas import Invoice, get_structured


INVOICE_SYSTEM = ("[task: invoice]\nYou read invoice images and copy the data exactly. "
                  "Dates use YYYY-MM-DD. Numbers have no currency symbols. "
                  "Copy the numbers you SEE; do not calculate them yourself.")


def extract_invoice(provider, image_bytes, mime="image/png"):
    messages = llm_client.make_image_message("Extract the invoice data from this image.",
                                             [(image_bytes, mime)], system=INVOICE_SYSTEM)
    return get_structured(Invoice, messages, provider=provider, task="invoice_extractor")


def _same(a, b):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 0.01
    return str(a).strip().lower() == str(b).strip().lower()


def compare_invoice(predicted, truth):
    """
    Field-level accuracy. Returns (accuracy, details).
    details = {field name: True/False}
    """
    details = {}
    for name in ["vendor", "invoice_number", "date", "currency", "subtotal", "tax", "total"]:
        details[name] = _same(predicted.get(name, ""), truth[name])
    details["number_of_lines"] = len(predicted.get("line_items", [])) == len(truth["line_items"])
    for i, true_line in enumerate(truth["line_items"]):
        pred_lines = predicted.get("line_items", [])
        pred_line = pred_lines[i] if i < len(pred_lines) else {}
        for key in ["description", "quantity", "unit_price", "amount"]:
            details[f"line{i + 1}_{key}"] = key in pred_line and _same(pred_line[key], true_line[key])
    accuracy = sum(details.values()) / len(details)
    return accuracy, details


def invoice_rows(invoice, filename=""):
    """Flatten an invoice into table rows (one row per line item) for CSV export."""
    rows = []
    for item in invoice.line_items:
        rows.append({"file": filename, "vendor": invoice.vendor, "invoice_number": invoice.invoice_number,
                     "date": invoice.date, "currency": invoice.currency,
                     "item": item.description, "quantity": item.quantity,
                     "unit_price": item.unit_price, "amount": item.amount,
                     "subtotal": invoice.subtotal, "tax": invoice.tax, "total": invoice.total})
    return rows
