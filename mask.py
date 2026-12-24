"""Sensor data pribadi. Dipakai SEBELUM data ditampilkan atau dikirim ke AI."""
import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE = re.compile(r"(?<![\w])(?:\+?62|0)[\s.-]?8(?:[\s.-]?\d){7,11}(?!\d)")


def mask_email(value: str) -> str:
    if not EMAIL.fullmatch(value or ""):
        return "(tidak valid)" if value else "(kosong)"
    name, domain = value.split("@", 1)
    return f"{name[0]}***@{domain}"


def mask_phone(value: str) -> str:
    digits = re.sub(r"\D", "", value or "")
    return f"{digits[:4]}****{digits[-3:]}" if len(digits) >= 8 else "(tidak valid)"


def mask_text(text: str) -> str:
    """Sensor email dan nomor HP yang terselip di teks bebas."""
    return PHONE.sub("[HP]", EMAIL.sub("[EMAIL]", text or ""))


def has_pii(text: str) -> bool:
    return bool(EMAIL.search(text or "") or PHONE.search(text or ""))
