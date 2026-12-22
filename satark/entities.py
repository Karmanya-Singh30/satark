"""Pull out the payment handles, phone numbers and amounts a message asks you to use."""

from __future__ import annotations

import re
from dataclasses import dataclass

# Handles of UPI apps and banks (the part after "@" in a UPI ID).
UPI_HANDLES = {
    "upi", "ybl", "ibl", "axl", "okaxis", "okhdfcbank", "okicici", "oksbi", "paytm",
    "ptyes", "ptsbi", "pthdfc", "ptaxis", "apl", "yapl", "rapl", "axisbank", "icici",
    "hdfcbank", "sbi", "kotak", "kbl", "barodampay", "pnb", "boi", "cnrb", "federal",
    "indus", "idfcbank", "idfcfirst", "yesbank", "aubank", "jupiteraxis", "fbl",
    "freecharge", "airtel", "jio", "waicici", "wahdfcbank", "waaxis", "wasbi", "superyes",
    "naviaxis", "abfspay", "slc", "timecosmos", "dbs", "hsbc", "citi", "sc", "rbl",
    "unionbank", "uboi", "centralbank", "indianbank", "mahb", "ucobank", "postbank", "ippb",
}

_UPI = re.compile(r"(?<![\w.\-])([a-zA-Z0-9.\-_]{2,64})@([a-zA-Z][a-zA-Z0-9]{1,30})(?![\w.@])")
_EMAIL = re.compile(r"(?<![\w.\-])[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)+")
_PHONE = re.compile(
    r"(?<![\w+])(?:(?:\+|00)91[\s\-]?|0)?([6-9]\d{4})[\s\-]?(\d{5})(?!\d)"
    r"|(?<!\d)(1800[\s\-]?\d{3}[\s\-]?\d{3,4}|1930|155260|14[0-9]{3})(?!\d)"
)
_AMOUNT = re.compile(
    r"(?i)(?:₹|rs\.?|inr|rupees?)\s?([\d,]+(?:\.\d{1,2})?)(?:\s?(lakh|lac|crore|cr|k))?"
    r"|(?<![\d,])([\d,]+(?:\.\d{1,2})?)\s?(?:₹|rs\.?|rupees?|/-)"
)
_OTP_LIKE = re.compile(r"(?i)\b(?:otp|code|pin)\D{0,20}(\d{4,8})\b")


@dataclass
class Entity:
    kind: str  # upi, phone, email, amount, helpline
    value: str
    start: int
    end: int

    def masked(self) -> str:
        """Partly hidden, for sharing in a report or forwarding to family."""
        v = self.value
        if self.kind == "phone" and len(re.sub(r"\D", "", v)) >= 10:
            digits = re.sub(r"\D", "", v)[-10:]
            return digits[:2] + "XXXXXX" + digits[-2:]
        if self.kind == "upi":
            name, handle = v.split("@", 1)
            return name[:2] + "***@" + handle
        return v


# Official helplines that a genuine message may point to.
OFFICIAL_NUMBERS = {"1930": "National Cyber Crime Helpline", "155260": "Cyber fraud helpline (older number)"}


def find_entities(message: str) -> list[Entity]:
    out: list[Entity] = []
    emails = [(m.start(), m.end()) for m in _EMAIL.finditer(message)]
    for m in _EMAIL.finditer(message):
        out.append(Entity("email", m.group(), m.start(), m.end()))
    for m in _UPI.finditer(message):
        if any(s <= m.start() < e for s, e in emails):
            continue
        handle = m.group(2).lower()
        if handle in UPI_HANDLES or re.fullmatch(r"ok[a-z]+|pt[a-z]+|wa[a-z]+", handle):
            out.append(Entity("upi", m.group(), m.start(), m.end()))
    otp_spans = [(m.start(1), m.end(1)) for m in _OTP_LIKE.finditer(message)]
    for m in _PHONE.finditer(message):
        if any(s <= m.start() < e for s, e in otp_spans):
            continue
        text = m.group().strip()
        digits = re.sub(r"\D", "", text)
        kind = "helpline" if digits in OFFICIAL_NUMBERS or digits.startswith("1800") else "phone"
        out.append(Entity(kind, text, m.start(), m.start() + len(m.group().rstrip())))
    for m in _AMOUNT.finditer(message):
        out.append(Entity("amount", m.group().strip(), m.start(), m.end()))
    out.sort(key=lambda e: e.start)
    return out


def parse_amount(text: str) -> float | None:
    m = _AMOUNT.search(text)
    if not m:
        return None
    num = (m.group(1) or m.group(3) or "").replace(",", "")
    try:
        value = float(num)
    except ValueError:
        return None
    unit = (m.group(2) or "").lower()
    value *= {"lakh": 1e5, "lac": 1e5, "crore": 1e7, "cr": 1e7, "k": 1e3}.get(unit, 1)
    return value
