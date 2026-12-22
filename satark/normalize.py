"""Text normalisation that undoes common evasion tricks.

Scammers dodge keyword filters with look-alike letters (Cyrillic "а" for "a"),
invisible characters, digits inside words ("acc0unt") and spaced-out letters
("K Y C"). We fold all of that into plain lowercase text, and we keep a map
from every character of the folded text back to the original message, so a
detector that matches on folded text can still highlight the original words.
"""

from __future__ import annotations

import re
from functools import lru_cache
import unicodedata
from dataclasses import dataclass

# Characters that render as nothing but break up words.
INVISIBLE = {
    "\u200b", "\u200c", "\u200d", "\u2060", "\ufeff", "\u00ad", "\u180e",
}

# Look-alike letters from other scripts that NFKC leaves alone.
HOMOGLYPHS = {
    # Cyrillic
    "а": "a", "е": "e", "о": "o", "р": "p", "с": "c", "у": "y", "х": "x",
    "і": "i", "ј": "j", "ѕ": "s", "ԁ": "d", "ɡ": "g", "һ": "h", "к": "k",
    "м": "m", "т": "t", "в": "b", "н": "h", "ո": "n", "ս": "u",
    "А": "a", "В": "b", "Е": "e", "К": "k", "М": "m", "Н": "h", "О": "o",
    "Р": "p", "С": "c", "Т": "t", "Х": "x", "У": "y", "І": "i",
    # Greek
    "α": "a", "ο": "o", "ρ": "p", "ν": "v", "τ": "t", "ι": "i", "κ": "k",
    "Α": "a", "Β": "b", "Ε": "e", "Ζ": "z", "Η": "h", "Ι": "i", "Κ": "k",
    "Μ": "m", "Ν": "n", "Ο": "o", "Ρ": "p", "Τ": "t", "Υ": "y", "Χ": "x",
}

# Small capital letters ("ᴀᴄᴄᴏᴜɴᴛ") that NFKC leaves alone.
SMALL_CAPS = dict(zip("ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡʏᴢ", "abcdefghijklmnopqrstuvwxyz"))
HOMOGLYPHS.update(SMALL_CAPS)

# Digit and symbol swaps, only applied inside words that also contain letters.
LEET = {"0": "o", "1": "i", "3": "e", "4": "a", "5": "s", "7": "t", "@": "a", "$": "s"}

_WORD = re.compile(r"[^\s]+")
_UNITS = {
    "am", "pm", "k", "g", "gb", "mb", "tb", "rs", "st", "nd", "rd", "th", "kg", "km",
    "cr", "l", "x", "hr", "hrs", "min", "mins", "yr", "yrs", "inr", "m", "s", "mm",
    "cm", "ml", "mg", "lac", "lakh", "kw", "w", "v", "mp", "fps", "hz", "d", "h", "p", "dt",
}
_SPACED = re.compile(r"(?<![a-z0-9])(?:[a-z](?:[ .\-_*]|  )){2,}[a-z](?![a-z0-9])")


@dataclass
class Folded:
    """Folded text plus a map back to the original message."""

    original: str
    text: str
    index: list[int]  # index[i] = position in `original` of folded char i

    def span(self, start: int, end: int) -> tuple[int, int]:
        """Map a folded [start, end) range to an original [start, end) range."""
        if start >= end or not self.index:
            return (0, 0)
        end = min(end, len(self.index))
        return (self.index[start], self.index[end - 1] + 1)

    @property
    def had_tricks(self) -> bool:
        return getattr(self, "_tricks", False)


def _is_latin(ch: str) -> bool:
    return ch.isascii() and ch.isalpha()


def _decoration(message: str, i: int) -> bool:
    """A combining accent on a Latin letter, or an emoji/symbol wedged inside a Latin word."""
    ch = message[i]
    cat = unicodedata.category(ch)
    prev = message[i - 1] if i else ""
    if cat == "Mn":
        return _is_latin(unicodedata.normalize("NFKC", prev)) or prev in HOMOGLYPHS
    if cat in ("So", "Sk") or 0x1F000 <= ord(ch) <= 0x1FAFF or ch == "\ufe0f":
        j = i - 1
        while j >= 0 and (unicodedata.category(message[j]) in ("So", "Sk", "Mn") or message[j] in INVISIBLE or message[j] == "\ufe0f"):
            j -= 1
        k = i + 1
        while k < len(message) and (unicodedata.category(message[k]) in ("So", "Sk", "Mn") or message[k] in INVISIBLE or message[k] == "\ufe0f"):
            k += 1
        before = message[j] if j >= 0 else ""
        after = message[k] if k < len(message) else ""
        return _is_latin(before) and _is_latin(after)
    return False


def _base(message: str) -> tuple[list[str], list[int], bool]:
    chars: list[str] = []
    index: list[int] = []
    tricks = False
    for i, ch in enumerate(message):
        if ch in INVISIBLE:
            tricks = True
            continue
        if _decoration(message, i):
            tricks = True
            continue
        if not ch.isascii() and ch.isalpha():
            # "ȧ", "é": a Latin letter with an accent folds to the plain letter
            bare = "".join(c for c in unicodedata.normalize("NFKD", ch) if unicodedata.category(c) != "Mn")
            if len(bare) == 1 and _is_latin(bare) and bare != ch:
                tricks = True
                chars.append(bare.lower())
                index.append(i)
                continue
        if ch == "l" and 0 < i < len(message) - 1 and message[i - 1].isupper() and message[i + 1].isupper():
            tricks = True  # "SlM": a small l standing in for a capital I
            chars.append("i")
            index.append(i)
            continue
        if ch in HOMOGLYPHS:
            tricks = True
            chars.append(HOMOGLYPHS[ch])
            index.append(i)
            continue
        folded = unicodedata.normalize("NFKC", ch)
        # Fullwidth and mathematical letters fold to ASCII under NFKC.
        if folded != ch and folded.isascii() and ch.isalpha():
            tricks = True
        for out in folded.lower():
            chars.append(out)
            index.append(i)
    return chars, index, tricks


def _leet(chars: list[str]) -> tuple[list[str], bool]:
    text = "".join(chars)
    out = list(chars)
    changed = False
    for m in _WORD.finditer(text):
        word = m.group()
        letters = sum(c.isascii() and c.isalpha() for c in word)
        swaps = [c for c in word if c in LEET]
        # Only words that are mostly letters: "acc0unt", "kyc-upd4te".
        # Leaves "500", "10am", "rs.4999" and UPI handles alone.
        if not swaps or letters < 2 or letters < len(swaps):
            continue
        if re.search(r"[/?=@#&]|\.[a-z]{2,}", word):  # links and handles are checked elsewhere
            continue
        if re.fullmatch(r"[\W_]*[0-9x*]+[\W_]*", word):  # masked numbers like 98xxxxxx05
            continue
        if re.search(r"(?i)x{3,}|\*{3,}", word):  # masked IDs like AAXXXXXX1R
            continue
        if re.fullmatch(r"[\W_]*[A-Za-z]{1,3}\d{1,4}[\W_]*", word):  # codes like MH12, AI302, KA05
            continue
        core = word.strip(".,;:!?()[]{}'\"")
        unit = re.fullmatch(r"[\d.,:/\-]+([a-z]{1,4})|([a-z]{1,4})[\d.,:/\-]+", core)
        if unit and (unit.group(1) or unit.group(2)) in _UNITS:
            continue
        for k, c in enumerate(word):
            if c in LEET:
                out[m.start() + k] = LEET[c]
                changed = True
    return out, changed


def _collapse_spaced(chars: list[str], index: list[int]) -> tuple[list[str], list[int], bool]:
    text = "".join(chars)
    keep = [True] * len(chars)
    changed = False
    for m in _SPACED.finditer(text):
        k = m.start()
        while k < m.end():
            if chars[k].isalpha():
                k += 1
                continue
            # a run of two separators marks a word gap: keep one as a space
            if k + 1 < m.end() and not chars[k + 1].isalpha():
                chars[k] = " "
                keep[k + 1] = False
                k += 2
                continue
            keep[k] = False
            k += 1
        changed = True
    new_chars = [c for c, k in zip(chars, keep) if k]
    new_index = [i for i, k in zip(index, keep) if k]
    return new_chars, new_index, changed


# SMS shorthand and dropped vowels ("ur acnt wil b blckd 2day"), expanded so the
# detectors read plain words. Only these words, and only whole tokens.
SHORTHAND = {
    "ur": "your", "u": "you", "wil": "will", "pls": "please", "plz": "please",
    "nw": "now", "2day": "today", "tdy": "today", "2nite": "tonight", "tonite": "tonight", "msg": "message",
    "acnt": "account", "acct": "account", "accnt": "account", "a/c": "account",
    "updt": "update", "upd8": "update", "pymt": "payment", "pmt": "payment", "immed": "immediately",
    "asap": "immediately", "kyc": "kyc", "txn": "transaction", "amt": "amount", "bal": "balance",
    "pl": "please", "hv": "have", "frm": "from", "wd": "with", "abt": "about", "bcoz": "because",
    "rkyc": "rekyc", "ekyc": "kyc", "e-kyc": "kyc",
}
KEY_WORDS = ["account", "blocked", "suspended", "deactivated", "disconnected", "update", "verify", "urgent",
             "immediately", "payment", "electricity", "tonight", "today", "refund", "lottery", "winner",
             "prize", "reward", "points", "expire", "expired", "customer", "password", "details", "number",
             "connection", "transfer", "deposit", "processing", "registration", "cashback", "officer",
             "police", "arrest", "warrant", "parcel", "delivery", "address", "complete", "pending", "click",
             "link", "below", "share", "claim", "redeem", "service", "suspend", "block", "will", "credited"]


def _skeleton(word: str) -> str:
    out = word[0] + "".join(c for c in word[1:] if c not in "aeiou")
    return re.sub(r"(.)\1+", r"\1", out)


# Words scam messages lean on. A disguised form of any of these ("sbmt", "vrfy") is
# folded back so the rules and the text model see the plain word. Every word here also
# appears in the training corpus or the development set, never only in a blind test set.
SCAM_VOCAB = """submit documents verify verification details detail immediately payment deposit refund reward
transfer customer service number register registration update account suspended blocked deactivated
disconnected electricity connection police arrest warrant parcel courier delivery lottery winner
congratulations password credit debit loan approved eligible claim cashback government scheme
financial apply application charges pending expired cancel complete process processing status
confirm receive received amount money balance wallet mobile message link click visit official
officer department income refund penalty fine legal notice court case customs seized profit returns
trading telegram whatsapp
bijli turant sampark khata inaam jaldi jayega""".split()


def _vocabulary() -> list[str]:
    """Key words plus every longer word in the bundled training corpus."""
    words = list(KEY_WORDS) + SCAM_VOCAB
    try:
        import json
        from pathlib import Path
        path = Path(__file__).resolve().parent.parent / "data" / "handwritten.jsonl"
        for line in path.read_text(encoding="utf-8").splitlines():
            words += re.findall(r"[a-z]{5,}", json.loads(line)["text"].lower())
    except (OSError, ValueError, KeyError):
        pass
    return words


_SKELETONS: dict[str, str] = {}
_AMBIGUOUS: set[str] = set()
for _w in _vocabulary():
    _k = _skeleton(_w)
    if _k in _SKELETONS and _SKELETONS[_k] != _w and _w not in KEY_WORDS:
        _AMBIGUOUS.add(_k)
    _SKELETONS.setdefault(_k, _w)
for _k in _AMBIGUOUS:
    if _SKELETONS[_k] not in KEY_WORDS:
        del _SKELETONS[_k]

# Real abbreviations that have no vowels; never treated as disguised words.
_NOT_DISGUISE = {"pls", "plz", "txn", "mpin", "cvv", "sms", "pnr", "gst", "nft", "rbi", "sbi", "pnb",
                 "hdfc", "kyc", "rkyc", "ekyc", "upi", "atm", "ifsc", "nach", "bhim", "dth", "lpg", "cng", "shr",
                 "msg", "frm", "thx", "thnx", "pymt", "pmt", "amt", "bal", "updt", "acct", "acnt", "mr", "mrs",
                 "dr", "st", "rd", "nd", "th", "km", "kg", "hrs", "mins", "pvt", "ltd", "jsc", "dl", "npci",
                 "cbse", "ncr", "nrb", "brb", "ttyl", "bkc", "tnc", "sqft", "gm", "gms", "ml",
                 "http", "https", "www"}


def vowel_dropped(message: str) -> list[str]:
    """Words written without their vowels ("blckd", "wllt"), which genuine senders don't do."""
    found = []
    for tok in re.findall(r"(?<![\w@/.\-])[A-Za-z]{4,}(?![\w@/:\-]|\.\w)", message):
        low = tok.lower()
        if low in _NOT_DISGUISE or low in _KNOWN or (tok.isupper() and len(tok) <= 5):
            continue
        if not any(c in "aeiou" for c in low[1:]) and low not in _Y_WORDS and _skeleton(low) in _SKELETONS:
            found.append(tok)
    return found
# Real words whose only vowel is "y".
_Y_WORDS = {"sync", "myth", "myths", "gyms", "hymn", "lynx", "rhythm", "crypt", "lynch", "nymph", "psych",
            "glyph", "tryst", "synth", "dryly", "slyly", "shyly", "byrd", "lyft", "entry", "empty", "angry",
            "only", "envy", "army", "ugly", "irctc", "nyc"}
_TOKEN = re.compile(r"[a-z]{2,}[-._*][a-z]{2,}|[a-z0-9/]+")
_SPLIT = re.compile(r"(?<![\w.@/])([A-Za-z]{2,})[-._*]([A-Za-z]{2,})(?![\w.@/])")


def split_words(message: str) -> list[str]:
    """Key words broken up with a dot, hyphen, star or underscore ("blo.cked", "ref-und")."""
    return [m.group() for m in _SPLIT.finditer(message)
            if (m.group(1) + m.group(2)).lower() in _TARGETS and m.group().lower() not in _KNOWN]


def _known_words() -> set[str]:
    """Every word in the training corpus and the development set: words we never 'correct'."""
    words = set(KEY_WORDS) | set(SCAM_VOCAB)
    try:
        import json
        from pathlib import Path
        root = Path(__file__).resolve().parent.parent / "data"
        for name in ("handwritten.jsonl", "realworld.jsonl"):
            for line in (root / name).read_text(encoding="utf-8").splitlines():
                words.update(re.findall(r"[a-z]+", json.loads(line)["text"].lower()))
    except (OSError, ValueError, KeyError):
        pass
    return words


_KNOWN = _known_words()
_TARGETS = sorted({w for w in list(KEY_WORDS) + SCAM_VOCAB if len(w) >= 5})


def _osa(a: str, b: str, cap: int) -> int:
    """Edit distance counting a swap of two neighbouring letters as one edit."""
    if abs(len(a) - len(b)) > cap:
        return cap + 1
    prev2, prev = None, list(range(len(b) + 1))
    for i in range(1, len(a) + 1):
        cur = [i] + [0] * len(b)
        for j in range(1, len(b) + 1):
            cost = a[i - 1] != b[j - 1]
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + cost)
            if prev2 is not None and i > 1 and j > 1 and a[i - 1] == b[j - 2] and a[i - 2] == b[j - 1]:
                cur[j] = min(cur[j], prev2[j - 2] + 1)
        prev2, prev = prev, cur
    return prev[-1]


@lru_cache(maxsize=4096)
def _misspelt(tok: str) -> str | None:
    """A key scam word written with one slip ("acocunt", "verfy", "suspnded"), if exactly
    one key word is that close. Real words from the corpus are never changed."""
    if len(tok) < 5 or tok in _KNOWN:
        return None
    cap = 2 if len(tok) >= 9 else 1
    best = [w for w in _TARGETS if w[0] == tok[0] and _osa(tok, w, cap) <= cap]
    return best[0] if len(best) == 1 else None


def _expand_shorthand(chars: list[str], index: list[int]) -> tuple[list[str], list[int], bool]:
    text = "".join(chars)
    out_c: list[str] = []
    out_i: list[int] = []
    pos = 0
    changed = False
    for m in _TOKEN.finditer(text):
        tok = m.group()
        if re.search(r"[-._*]", tok):
            # "blo-cked", "ref.und": a key word split by punctuation
            joined = re.sub(r"[-._*]", "", tok)
            rep = joined if joined in _TARGETS and tok not in _KNOWN else None
            if rep is None:
                continue
        else:
            rep = SHORTHAND.get(tok)
        # vowel-dropped words only ("blckd", "dscnctd"); a real word like "spend" keeps its vowels
        if rep is None and len(tok) >= 4 and tok.isalpha() and not any(c in "aeiou" for c in tok[1:]) \
                and tok not in _Y_WORDS:
            cand = _SKELETONS.get(_skeleton(tok))
            if cand and cand != tok and len(cand) - len(tok) <= 6:
                rep = cand
        if rep is None and tok.isalpha():
            rep = _misspelt(tok)
        if rep is None or rep == tok:
            continue
        out_c.extend(chars[pos:m.start()])
        out_i.extend(index[pos:m.start()])
        anchor = index[m.start():m.end()]
        for k, ch in enumerate(rep):
            out_c.append(ch)
            out_i.append(anchor[min(k, len(anchor) - 1)])
        pos = m.end()
        changed = True
    out_c.extend(chars[pos:])
    out_i.extend(index[pos:])
    return out_c, out_i, changed


ENABLED = True  # switched off only by the robustness experiment


def fold(message: str) -> Folded:
    """Return the folded form of `message` with an offset map."""
    if not ENABLED:
        plain = Folded(original=message, text=message.lower(), index=list(range(len(message))))
        plain._tricks = False  # type: ignore[attr-defined]
        return plain
    chars, index, tricks = _base(message)
    chars, leet = _leet(chars)
    chars, index, spaced = _collapse_spaced(chars, index)
    chars, index, _ = _expand_shorthand(chars, index)
    folded = Folded(original=message, text="".join(chars), index=index)
    folded._tricks = tricks or leet  # type: ignore[attr-defined]
    folded.spaced = spaced  # type: ignore[attr-defined]
    return folded


def _hidden_in_latin(message: str) -> bool:
    """Invisible characters between Latin letters. (ZWJ/ZWNJ are normal inside Hindi text.)"""
    for i, ch in enumerate(message):
        if ch in INVISIBLE:
            before = message[i - 1] if i else ""
            after = message[i + 1] if i + 1 < len(message) else ""
            if (before.isascii() and before.isalpha()) or (after.isascii() and after.isalpha()):
                return True
    return False


def evasion_report(message: str) -> list[str]:
    """Plain-language list of evasion tricks found in the raw message."""
    found = []
    if _hidden_in_latin(message):
        found.append("invisible characters hidden between letters")
    if any(ch in HOMOGLYPHS for ch in message):
        found.append("letters from another alphabet that look like English ones")
    if any(_decoration(message, i) for i in range(len(message))):
        found.append("accents or emoji stuck inside words")
    if any(unicodedata.normalize("NFKC", ch) != ch and ch.isalpha() and unicodedata.normalize("NFKC", ch).isascii() for ch in message):
        found.append("stylised or full-width letters")
    chars, _, _ = _base(message)
    _, leet = _leet(chars)
    if leet:
        found.append("digits swapped in for letters inside words")
    if vowel_dropped(message):
        found.append("words with their vowels taken out")
    if split_words(message):
        found.append("words broken up with dots or dashes")
    return found
