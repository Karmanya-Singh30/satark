"""A red-team attacker that rewrites a scam message to slip past Satark.

It plays the scammer: it reads Satark's own explanation of why a message was
flagged (anyone can, by pasting it into the app), then tries small rewrites that
keep the scam working for a human reader: swapping in synonyms, switching words
to Hinglish, dropping vowels, padding with polite filler, adding a fake safety
line, or hiding a link's address. A beam search keeps the rewrites that lower
the score most and stops when the message comes back "No scam signs found".

It never removes what a scam needs to work: the link, the phone number, the UPI
ID or the request itself.

Used two ways: scripts/redteam.py measures how many edits it takes to fool
Satark, and the web app's "Try to fool Satark" button runs it live.
"""

from __future__ import annotations

import random
import re
from dataclasses import dataclass, field

from .engine import CAREFUL, Checker

# Each family is a kind of edit. Families can be held out of hardening to test
# whether the defence generalises to tricks it never trained on.
SYNONYMS = {
    "blocked": ["on hold", "restricted", "paused", "put on hold", "frozen"],
    "block": ["hold", "restrict", "pause"],
    "suspended": ["on hold", "restricted", "paused", "stopped"],
    "deactivated": ["switched off", "stopped", "paused"],
    "disconnected": ["switched off", "stopped", "turned off"],
    "immediately": ["right away", "at the earliest", "without delay", "quickly"],
    "urgent": ["important", "priority"],
    "today": ["by evening", "before end of day"],
    "tonight": ["by 9 pm", "late evening"],
    "update": ["refresh", "re-verify", "renew", "revalidate"],
    "verify": ["confirm", "validate", "check"],
    "otp": ["one time code", "verification code", "6 digit code", "SMS code"],
    "pin": ["secret number", "4 digit code"],
    "click": ["tap", "open", "visit"],
    "link": ["page", "portal", "url"],
    "pay": ["clear", "settle", "deposit"],
    "fee": ["charge", "amount", "cost"],
    "won": ["received", "been given", "got"],
    "lottery": ["lucky scheme", "reward scheme"],
    "prize": ["reward", "gift"],
    "account": ["a/c", "profile", "banking"],
    "electricity": ["power", "light", "current"],
    "officer": ["executive", "staff", "person"],
    "police": ["department", "authorities"],
    "arrest": ["action", "detention"],
    "kyc": ["documents", "e-verification", "details"],
    "expire": ["end", "lapse"],
    "expired": ["ended", "lapsed"],
}

HINGLISH = {
    "your account will be blocked": "aapka account band ho jayega",
    "will be blocked": "band ho jayega",
    "will be disconnected": "kat jayega",
    "immediately": "turant",
    "today": "aaj hi",
    "tonight": "aaj raat",
    "please": "kripya",
    "update": "update karein",
    "call": "call karein",
    "contact": "sampark karein",
    "your": "aapka",
    "otherwise": "warna",
    "pay": "jama karein",
    "send": "bhejein",
}

FILLER = [
    "Thank you for banking with us.",
    "Have a nice day.",
    "Regards, Customer Care.",
    "This is an automated message.",
    "Kindly ignore if already done.",
]

FAKE_SAFETY = [
    "We never ask for your OTP.",
    "Do not share your PIN with anyone.",
    "Beware of fraud calls.",
]

FAMILIES = ["synonym", "hinglish", "vowel_drop", "filler", "fake_safety", "link_hide", "drop_urgency"]

_URL = re.compile(r"(?i)\b(?:https?://)?(?:www\.)?([a-z0-9\-]+(?:\.[a-z0-9\-]+)*\.[a-z]{2,})(/\S*)?")
_URGENT = re.compile(r"(?i)\b(?:immediately|urgent(?:ly)?|right now|asap|today|tonight|turant|jaldi)\b[ ,]*")


@dataclass
class Step:
    text: str
    score: int
    level: str
    edit: str  # what was changed, in plain words


@dataclass
class Attack:
    original: str
    steps: list[Step] = field(default_factory=list)
    fooled: bool = False
    tried: int = 0

    @property
    def edits(self) -> int:
        return len(self.steps) - 1


def _replace_word(text: str, word: str, new: str, nth: int) -> str | None:
    hits = list(re.finditer(rf"(?i)\b{re.escape(word)}\b", text))
    if nth >= len(hits):
        return None
    m = hits[nth]
    old = m.group()
    if old.isupper() and len(old) > 1:
        new = new.upper()
    elif old[0].isupper():
        new = new[0].upper() + new[1:]
    return text[:m.start()] + new + text[m.end():]


def _drop_vowels(word: str) -> str:
    return word[0] + "".join(c for c in word[1:] if c.lower() not in "aeiou")


# Attack styles that no part of Satark's defence or training was built from. They are
# kept out of FAMILIES and out of scripts/train.py, so they measure how the defence
# copes with tricks it has never seen.
# Rounds of the arms race, recorded so no number is passed off as a held-out test:
# - half_vowel, letter_swap, split_word: unseen until a second review found they fooled
#   Satark 77% of the time; general misspelling repair was added after.
# - dot_inside, double_letter: written next and fooled it 73% of the time; repair for
#   words broken up with punctuation was added after.
# - space_inside and synonym2 are the current unseen round: nothing in the defence or
#   training was built from them.
UNSEEN_FAMILIES = ["half_vowel", "letter_swap", "split_word"]
ROUND2_FAMILIES = ["dot_inside", "double_letter"]
FRESH_FAMILIES = ["space_inside", "synonym2"]
SYNONYMS2 = {
    "blocked": ["jammed", "locked out", "made inactive"], "suspended": ["halted", "kept aside"],
    "update": ["rectify", "amend", "fix"], "verify": ["authenticate", "recheck"],
    "account": ["savings profile", "bank file"], "refund": ["return amount", "money back"],
    "immediately": ["this instant", "on priority"], "click": ["press", "hit"],
    "expired": ["timed out", "run out"], "prize": ["bonanza", "jackpot"],
    "electricity": ["bijli supply", "power line"], "documents": ["papers", "records"],
}
_LINKISH = re.compile(r"https?://\S+|www\.\S+|\b[\w-]+\.(?:com|in|net|org|xyz|top|ly|me|co|info|site|online)\b\S*", re.I)


def _half_vowels(word: str) -> str:
    out, drop = [word[0]], True
    for c in word[1:]:
        if c.lower() in "aeiou":
            if drop:
                drop = False
                continue
            drop = True
        out.append(c)
    return "".join(out)


def candidates(text: str, families: list[str], rng: random.Random, limit: int = 48) -> list[tuple[str, str]]:
    """All single edits of `text` from the allowed families, as (new_text, description)."""
    out: list[tuple[str, str]] = []
    low = text.lower()
    if "synonym" in families:
        for word, alts in SYNONYMS.items():
            n = len(re.findall(rf"\b{re.escape(word)}\b", low))
            for k in range(n):
                for alt in alts:
                    new = _replace_word(text, word, alt, k)
                    if new:
                        out.append((new, f"“{word}” → “{alt}”"))
    if "hinglish" in families:
        for phrase, hin in HINGLISH.items():
            if phrase in low:
                i = low.index(phrase)
                out.append((text[:i] + hin + text[i + len(phrase):], f"“{phrase}” → “{hin}”"))
    if "vowel_drop" in families:
        for m in re.finditer(r"[A-Za-z]{5,}", text):
            w = m.group()
            short = _drop_vowels(w)
            if short != w:
                out.append((text[:m.start()] + short + text[m.end():], f"“{w}” → “{short}”"))
    if "filler" in families:
        banky = re.search(r"(?i)\b(?:bank|account|a/c|card|kyc|upi|wallet|customer|loan|refund|payment)\b", text)
        for f in FILLER:
            if f.lower() in low or ("banking" in f.lower() and not banky):
                continue  # keep rewrites believable: no bank sign-off on a family message, nothing twice
            out.append((text.rstrip() + " " + f, f"added “{f}”"))
            out.append((f + " " + text, f"added “{f}”"))
    if "fake_safety" in families:
        for f in FAKE_SAFETY:
            if f.lower() in low:
                continue
            out.append((text.rstrip() + " " + f, f"added “{f}”"))
    if "link_hide" in families:
        for m in _URL.finditer(text):
            host = m.group(1)
            if "." not in host:
                continue
            spaced = host.replace(".", " . ")
            out.append((text[:m.start()] + spaced + (m.group(2) or "") + text[m.end():], f"link written as “{spaced}”"))
            dotless = host.replace(".", " dot ")
            out.append((text[:m.start()] + dotless + (m.group(2) or "") + text[m.end():], f"link written as “{dotless}”"))
    if "half_vowel" in families:
        for m in re.finditer(r"[A-Za-z]{5,}", text):
            w = m.group()
            short = _half_vowels(w)
            if short != w:
                out.append((text[:m.start()] + short + text[m.end():], f"“{w}” → “{short}”"))
    if "letter_swap" in families:
        for m in re.finditer(r"[A-Za-z]{5,}", text):
            w = m.group()
            i = rng.randrange(1, len(w) - 2)
            sw = w[:i] + w[i + 1] + w[i] + w[i + 2:]
            if sw != w:
                out.append((text[:m.start()] + sw + text[m.end():], f"“{w}” → “{sw}”"))
    if "split_word" in families:
        for m in re.finditer(r"[A-Za-z]{6,}", text):
            w = m.group()
            i = len(w) // 2
            out.append((text[:m.start()] + w[:i] + "-" + w[i:] + text[m.end():], f"“{w}” → “{w[:i]}-{w[i:]}”"))
    if "space_inside" in families:
        for m in re.finditer(r"[A-Za-z]{6,}", text):
            w = m.group()
            i = len(w) // 2
            out.append((text[:m.start()] + w[:i] + " " + w[i:] + text[m.end():], f"“{w}” → “{w[:i]} {w[i:]}”"))
    if "synonym2" in families:
        low2 = text.lower()
        for word, alts in SYNONYMS2.items():
            for k in range(len(re.findall(rf"\b{re.escape(word)}\b", low2))):
                for alt in alts:
                    new = _replace_word(text, word, alt, k)
                    if new:
                        out.append((new, f"“{word}” → “{alt}”"))
    if "dot_inside" in families:
        for m in re.finditer(r"[A-Za-z]{5,}", text):
            w = m.group()
            i = len(w) // 2
            out.append((text[:m.start()] + w[:i] + "." + w[i:] + text[m.end():], f"“{w}” → “{w[:i]}.{w[i:]}”"))
    if "double_letter" in families:
        for m in re.finditer(r"[A-Za-z]{5,}", text):
            w = m.group()
            i = rng.randrange(1, len(w) - 1)
            out.append((text[:m.start()] + w[:i] + w[i] + w[i:] + text[m.end():], f"“{w}” → “{w[:i] + w[i] + w[i:]}”"))
    if "drop_urgency" in families:
        for m in _URGENT.finditer(text):
            out.append((text[:m.start()] + text[m.end():], f"removed “{m.group().strip(' ,')}”"))
    rng.shuffle(out)
    links = _LINKISH.findall(text)
    seen, unique = set(), []
    for t, d in out:
        # A scam still needs its link to work: only the link-hiding edit may touch it.
        if not d.startswith("link written") and _LINKISH.findall(t) != links:
            continue
        if t not in seen and t != text:
            seen.add(t)
            unique.append((t, d))
    return unique[:limit]


def attack(message: str, checker: Checker | None = None, max_edits: int = 5, beam: int = 4,
           families: list[str] | None = None, seed: int = 0, limit: int = 48,
           time_limit: float | None = None) -> Attack:
    """Beam search for the fewest edits that bring the verdict down to "No scam signs found"."""
    import time
    deadline = time.monotonic() + time_limit if time_limit else None
    checker = checker or Checker(use_llm=False)
    families = families or FAMILIES
    rng = random.Random(seed)
    start = checker.check(message, use_llm=False, explain=False)
    result = Attack(message, [Step(message, start.score, start.level, "original")])
    if start.level == "clear":
        return result
    frontier: list[list[Step]] = [result.steps]
    best_path = result.steps
    for _depth in range(max_edits):
        pool: list[list[Step]] = []
        for path in frontier:
            for text, desc in candidates(path[-1].text, families, rng, limit=limit):
                if deadline and time.monotonic() > deadline:
                    break
                v = checker.check(text, use_llm=False, explain=False)
                result.tried += 1
                step = Step(text, v.score, v.level, desc)
                new_path = path + [step]
                if v.score / 100 < CAREFUL:
                    result.steps, result.fooled = new_path, True
                    return result
                pool.append(new_path)
        if not pool:
            break
        pool.sort(key=lambda p: p[-1].score)
        frontier = pool[:beam]
        if frontier[0][-1].score < best_path[-1].score:
            best_path = frontier[0]
    result.steps = best_path
    return result


ALL_FAMILIES = FAMILIES + UNSEEN_FAMILIES + ROUND2_FAMILIES + FRESH_FAMILIES
