import csv
import io
import re
from pypdf import PdfReader
from app.security.sanitizer import sanitize_untrusted_text


def parse_csv_quotations(raw_bytes: bytes) -> tuple[list[dict], list[str]]:
    """
    Parse CSV quotation rows safely.
    Expected columns (case-insensitive): vendor_name, quoted_price, shipping_cost,
    additional_charges, delivery_days, warranty_months, payment_terms, notes.
    """
    text = raw_bytes.decode("utf-8", errors="replace")
    reader = csv.DictReader(io.StringIO(text))
    rows: list[dict] = []
    security_flags: list[str] = []

    for row in reader:
        normalized = {str(k).strip().lower(): (v or "").strip() for k, v in row.items() if k is not None}
        vendor_raw = normalized.get("vendor_name") or normalized.get("supplier") or ""
        price_raw = normalized.get("quoted_price") or normalized.get("price") or "0"
        if not vendor_raw:
            continue

        vendor_clean, v_flags = sanitize_untrusted_text(vendor_raw, max_length=160)
        notes_clean, n_flags = sanitize_untrusted_text(normalized.get("notes", ""), max_length=1000)
        terms_clean, t_flags = sanitize_untrusted_text(
            normalized.get("payment_terms", "Net 30"), max_length=120
        )
        security_flags.extend(v_flags + n_flags + t_flags)

        def to_float(val: str) -> float:
            cleaned = re.sub(r"[^\d.]", "", val)
            return float(cleaned) if cleaned else 0.0

        def to_int(val: str, default: int) -> int:
            cleaned = re.sub(r"[^\d]", "", val)
            return int(cleaned) if cleaned else default

        rows.append(
            {
                "vendor_name": vendor_clean,
                "quoted_price": to_float(price_raw),
                "shipping_cost": to_float(normalized.get("shipping_cost", "0")),
                "additional_charges": to_float(normalized.get("additional_charges", "0")),
                "confirmed_discount": to_float(normalized.get("confirmed_discount", "0")),
                "delivery_days": to_int(normalized.get("delivery_days", "14"), 14),
                "warranty_months": to_int(normalized.get("warranty_months", "12"), 12),
                "payment_terms": terms_clean or "Net 30",
                "notes": notes_clean,
            }
        )

    return rows, security_flags


def parse_pdf_quotation(raw_bytes: bytes) -> tuple[dict, list[str]]:
    """
    Safely extract quotation fields from an uploaded PDF without executing embedded content.
    """
    reader = PdfReader(io.BytesIO(raw_bytes))
    extracted_pages: list[str] = []
    for page in reader.pages[:10]:
        extracted_pages.append(page.extract_text() or "")

    full_text = "\n".join(extracted_pages)
    cleaned_text, flags = sanitize_untrusted_text(full_text, max_length=4000)

    vendor_match = re.search(r"(?i)(?:vendor|supplier|from)\s*[:\-]\s*([^\n\r]{2,100})", cleaned_text)
    price_match = re.search(r"(?i)(?:total|quoted\s*price|price|amount)\s*[:\-]?\s*(?:₹|INR|Rs\.?)?\s*([\d,]+(?:\.\d{1,2})?)", cleaned_text)
    delivery_match = re.search(r"(?i)(?:delivery|lead\s*time)\s*[:\-]?\s*(\d{1,3})\s*days?", cleaned_text)
    warranty_match = re.search(r"(?i)warranty\s*[:\-]?\s*(\d{1,3})\s*months?", cleaned_text)

    quoted_price = 0.0
    if price_match:
        quoted_price = float(price_match.group(1).replace(",", ""))

    return {
        "vendor_name": vendor_match.group(1).strip() if vendor_match else "Parsed PDF Supplier",
        "quoted_price": quoted_price,
        "shipping_cost": 0.0,
        "additional_charges": 0.0,
        "confirmed_discount": 0.0,
        "delivery_days": int(delivery_match.group(1)) if delivery_match else 14,
        "warranty_months": int(warranty_match.group(1)) if warranty_match else 12,
        "payment_terms": "Net 30",
        "notes": cleaned_text[:600],
    }, flags
