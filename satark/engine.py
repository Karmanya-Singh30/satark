"""Put the detectors together and decide what to tell the person."""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

from . import llm as llm_mod
from .entities import Entity, find_entities
from .model import TextModel
from .normalize import evasion_report, fold
from .tactics import BY_CODE, NAMES_HI, Hit, find_tactics
from .urls import Link, find_links

import json
import math
from pathlib import Path

MAX_CHARS = 5000
LIKELY = 0.8
CAREFUL = 0.5
FUSION_PATH = Path(__file__).resolve().parent / "assets" / "fusion.json"
_DEFAULT_FUSION = {"rule_weight": 4.6, "model_weight": 3.4, "bias": -3.06}


def _load_fusion() -> dict:
    try:
        return json.loads(FUSION_PATH.read_text())
    except (OSError, ValueError):
        return dict(_DEFAULT_FUSION)


def fuse(rule_risk: float, model_prob: float | None, params: dict) -> float:
    """Learned blend of rule evidence and the text model.

    Without a text model the model term is set to a neutral 0.5. Strong rule
    evidence is never pulled down by the model: the result is at least the rule risk.
    """
    p = 0.5 if model_prob is None else model_prob
    z = params["rule_weight"] * rule_risk + params["model_weight"] * p + params["bias"]
    return max(rule_risk, 1 / (1 + math.exp(-z)))

LEVELS = {
    "scam": ("Likely scam", "यह ठगी लगती है"),
    "careful": ("Be careful", "सावधान रहें"),
    "clear": ("No scam signs found", "ठगी के संकेत नहीं मिले"),
}

# Which scam a combination of tactics points to, most specific first.
FAMILIES = [
    ("Digital arrest scam", "डिजिटल अरेस्ट ठगी", lambda c: "legal_threat" in c and ("authority_claim" in c or "secrecy" in c or "courier" in c)),
    ("Fake police or legal threat", "पुलिस या कानूनी कार्रवाई की झूठी धमकी", lambda c: "legal_threat" in c),
    ("Fake police call about a relative", "रिश्तेदार के नाम पर नकली पुलिस कॉल", lambda c: "authority_claim" in c and "family_emergency" in c),
    ("UPI “receive money” trick", "यूपीआई “पैसे पाने” की चाल", lambda c: "upi_receive_trick" in c),
    ("Sextortion threat", "निजी वीडियो के नाम पर ब्लैकमेल", lambda c: "sextortion" in c),
    ("Fake electricity or gas bill", "नकली बिजली या गैस बिल", lambda c: "electricity" in c),
    ("Fake loan offer", "नकली लोन ऑफ़र", lambda c: "loan_bait" in c),
    ("Remote-control app scam", "फ़ोन कंट्रोल करने वाले ऐप की ठगी", lambda c: "control_app" in c and "prize_bait" not in c),
    ("Fake tech support or hacked-account alert", "नकली टेक सपोर्ट या हैक खाते का अलर्ट", lambda c: "tech_support" in c),
    ("Fake “order placed” alert", "नकली “ऑर्डर हुआ” अलर्ट", lambda c: "fake_purchase" in c),
    ("Code theft by a “friend” or “relative”", "जान-पहचान वाले के नाम पर कोड की चोरी", lambda c: "otp_relay" in c),
    ("Family emergency scam", "परिवार के नाम पर ठगी", lambda c: "family_emergency" in c),
    ("Task-based job scam", "टास्क वाली नौकरी की ठगी", lambda c: "task_job" in c),
    ("Investment scam", "निवेश ठगी", lambda c: "investment" in c or "stock_tips" in c),
    ("“Money sent by mistake” trick", "“गलती से पैसे भेजे” वाली चाल", lambda c: "refund_trick" in c),
    ("Fake government scheme", "नकली सरकारी योजना", lambda c: "govt_scheme" in c),
    ("Fake income tax refund", "नकली आयकर रिफंड", lambda c: "tax_refund" in c),
    ("Boss or friend gift-card scam", "बॉस या दोस्त के नाम पर गिफ्ट कार्ड ठगी", lambda c: "gift_card" in c),
    ("Fake job offer", "नकली नौकरी का झाँसा", lambda c: "job_bank_details" in c),
    ("Lottery or prize scam", "लॉटरी या इनाम की ठगी", lambda c: "prize_bait" in c),
    ("Fake courier or customs message", "नकली कूरियर या कस्टम संदेश", lambda c: "courier" in c),
    ("Message written to fool AI checkers", "एआई जाँच को धोखा देने वाला संदेश", lambda c: "ai_manipulation" in c),
    ("KYC, OTP or account-block scam", "केवाईसी, ओटीपी या खाता बंद होने की ठगी", lambda c: bool({"account_threat", "credential_request", "kyc_update"} & c)),
    ("Phishing link", "फ़िशिंग लिंक", lambda c: "link" in c),
    ("Payment request from an unknown sender", "अनजान व्यक्ति से पैसों की माँग", lambda c: "payment_request" in c),
]
# Shown when a message is flagged but matches none of the families above.
OTHER_FAMILY = ("Other scam signs", "ठगी के दूसरे संकेत")


@dataclass
class Evidence:
    kind: str  # tactic, link, evasion, sender, model, ai
    code: str
    title: str
    why: str
    why_hi: str = ""
    title_hi: str = ""
    weight: float = 0.0
    spans: list[tuple[int, int]] = field(default_factory=list)
    quotes: list[str] = field(default_factory=list)
    source: str = "rules"  # rules, text model, local AI


@dataclass
class Verdict:
    level: str
    label: str
    label_hi: str
    score: int
    family: str | None
    family_hi: str | None
    evidence: list[Evidence]
    protective: list[str]
    links: list[dict]
    entities: list[dict]
    text_model: dict | None
    local_ai: dict
    disagreement: str | None
    disagreement_hi: str | None
    actions: list[str]
    actions_hi: list[str]
    report_text: str
    family_warning: str
    family_warning_hi: str
    checked_at: str
    rule_risk: float = 0.0
    seen_before: list[dict] = field(default_factory=list)
    counterfactual: dict | None = None

    def to_dict(self) -> dict:
        return asdict(self)


def _combine(weights: list[float]) -> float:
    r = 0.0
    for w in weights:
        r = 1 - (1 - r) * (1 - w)
    return r


HARD_REQUESTS = {"credential_request", "upi_receive_trick", "control_app", "payment_request", "refund_trick", "otp_relay",
                 "sextortion", "gift_card"}
REQUESTS = {"credential_request", "kyc_update", "payment_request", "upi_receive_trick", "control_app", "click_bait",
            "otp_relay", "sextortion", "govt_scheme", "tech_support", "fake_purchase", "gift_card", "tax_refund",
            "job_bank_details"}
_ADDRESSED = re.compile(
    r"\b(?:you|your|yours|u|ur|dear|sir|madam|customer|user|consumer|aap|aapka|aapke|aapki|aapko|"
    r"mom|mum|mummy|maa|dad|papa|didi|bhaiya|beta|uncle|aunty|"
    r"tum|tumhara|tera|tumhe)\b|आप|आपका|आपके|आपकी|आपको|प्रिय|ग्राहक|उपभोक्ता")
_FIRST_PERSON = re.compile(r"\b(?:i|i'm|im|my|me|mine|mera|meri|mere|mujhe|maine|hum|hamara)\b|मेरा|मेरी|मुझे|मैंने|हमारा")
_ADVISORY = re.compile(r"(?i)beware|never|fake|fraud|1930|cybercrime|no\s+such|सावधान|धोखाधड़ी|फर्जी")
_SENDER_HEADER = re.compile(r"^[A-Z]{2}-[A-Z0-9]{3,9}(?:-[PSTG])?$", re.I)
_SENDER_PHONE = re.compile(r"^\+?(?:91)?[\s\-]?[6-9]\d{9}$")
_CLAIMS_ORG = re.compile(
    r"\b(?:bank|sbi|hdfc|icici|axis|kotak|pnb|paytm|phonepe|rbi|trai|electricity|bijli|india\s*post|"
    r"income\s*tax|uidai|aadhaa?r|customs|police|cbi|fedex|dhl|amazon|flipkart|airtel|jio|irctc|lic|epfo)\b", re.I)


def registered_sender(sender: str | None) -> bool:
    """A DLT-registered SMS header such as AX-HDFCBK-T or VM-SBIINB."""
    return bool(sender and _SENDER_HEADER.match(sender.strip()))


def _sender_evidence(sender: str | None, folded_text: str) -> Evidence | None:
    if not sender:
        return None
    s = sender.strip()
    digits = re.sub(r"[\s\-]", "", s)
    if _SENDER_PHONE.match(digits) and _CLAIMS_ORG.search(folded_text):
        return Evidence(
            "sender", "personal_number_sender",
            "Sent from a personal mobile number",
            "Banks, government offices and big companies send SMS from registered sender names "
            "(like AX-HDFCBK-T), not from a 10-digit mobile number.",
            "बैंक, सरकारी दफ़्तर और बड़ी कंपनियाँ पंजीकृत नाम (जैसे AX-HDFCBK-T) से एसएमएस भेजती हैं, "
            "10 अंकों वाले मोबाइल नंबर से नहीं।",
            "निजी मोबाइल नंबर से भेजा गया", 0.35)
    return None


def _actions(codes: set[str], level: str) -> tuple[list[str], list[str]]:
    en: list[str] = []
    hi: list[str] = []
    if level == "clear":
        return (
            ["No warning signs were found, but Satark can miss new tricks. If the message asks for money or an OTP, check with the company on its official app or number."],
            ["कोई चेतावनी संकेत नहीं मिला, लेकिन नई चालें छूट सकती हैं। अगर संदेश पैसे या ओटीपी माँगे, तो कंपनी के आधिकारिक ऐप या नंबर से पुष्टि करें।"],
        )
    en.append("Don't click the links or call the numbers in this message.")
    hi.append("इस संदेश के लिंक न खोलें और इसमें दिए नंबरों पर फ़ोन न करें।")
    if "legal_threat" in codes or "authority_claim" in codes:
        en.append("Hang up. Police, CBI and customs never question or arrest anyone over a video call.")
        hi.append("फ़ोन काट दें। पुलिस, सीबीआई या कस्टम कभी वीडियो कॉल पर पूछताछ या गिरफ्तारी नहीं करते।")
    if "upi_receive_trick" in codes:
        en.append("Never enter your UPI PIN to receive money. Decline the request.")
        hi.append("पैसे पाने के लिए कभी यूपीआई पिन न डालें। रिक्वेस्ट को अस्वीकार करें।")
    if "control_app" in codes:
        en.append("Don't install the app. If you already did, uninstall it and call your bank from the number on your card.")
        hi.append("ऐप इंस्टॉल न करें। अगर कर लिया है, तो हटा दें और कार्ड पर लिखे नंबर से बैंक को फ़ोन करें।")
    if "family_emergency" in codes:
        en.append("Call the person on the number you already have for them before sending anything.")
        hi.append("कुछ भी भेजने से पहले उस व्यक्ति को उनके पुराने नंबर पर फ़ोन करें।")
    if "electricity" in codes:
        en.append("Check your bill in your electricity board's official app or website.")
        hi.append("अपना बिल बिजली विभाग के आधिकारिक ऐप या वेबसाइट पर जाँचें।")
    if "job_bank_details" in codes:
        en.append("Call the company on the number from its official website before sending bank or ID details.")
        hi.append("बैंक या पहचान की जानकारी भेजने से पहले कंपनी को उसकी आधिकारिक वेबसाइट वाले नंबर पर फ़ोन करें।")
    if {"account_threat", "credential_request", "kyc_update"} & codes:
        en.append("Check your account only through your bank's official app or the number on the back of your card.")
        hi.append("अपना खाता केवल बैंक के आधिकारिक ऐप या कार्ड के पीछे लिखे नंबर से जाँचें।")
    en.append("If you already paid or shared an OTP, call 1930 right away and report it at cybercrime.gov.in.")
    hi.append("अगर आपने पैसे भेज दिए हैं या ओटीपी बता दिया है, तो तुरंत 1930 पर फ़ोन करें और cybercrime.gov.in पर शिकायत करें।")
    en.append("If you lost nothing, you can report the message on Sanchar Saathi (Chakshu) at sancharsaathi.gov.in.")
    hi.append("अगर कोई नुकसान नहीं हुआ है, तो संचार साथी (चक्षु) sancharsaathi.gov.in पर संदेश की शिकायत कर सकते हैं।")
    return en, hi


def _report(message: str, family: str | None, evidence: list[Evidence], links: list[Link],
            entities: list[Entity], sender: str | None, when: str) -> str:
    lines = [
        "Suspected fraud message report (drafted by Satark; review before filing)",
        f"Date checked: {when}",
        f"Sender: {sender or '(fill in the number or sender name)'}",
        "Received via: (SMS / WhatsApp / call / email)",
        f"Suspected type: {family or 'Unclear'}",
        "",
        "Message text:",
        message.strip(),
        "",
    ]
    if links:
        lines.append("Links in the message (made unclickable):")
        lines += [f"- {l.defanged()}" for l in links]
    phones = [e for e in entities if e.kind == "phone"]
    upis = [e for e in entities if e.kind == "upi"]
    if phones:
        lines.append("Phone numbers in the message:")
        lines += [f"- {e.value}" for e in phones]
    if upis:
        lines.append("UPI IDs in the message:")
        lines += [f"- {e.value}" for e in upis]
    tactics = [e.title for e in evidence if e.kind in ("tactic", "link", "sender")]
    if tactics:
        lines.append("Warning signs:")
        lines += [f"- {t}" for t in dict.fromkeys(tactics)]
    return "\n".join(lines)


def _family_warning(family: str | None, family_hi: str | None, codes: set[str]) -> tuple[str, str]:
    name = family or "scam message"
    en = (f"Warning: a {name.lower()} is going around. "
          "Don't click its links, don't call its numbers and never share an OTP or UPI PIN. "
          "If anyone has lost money, call 1930 immediately.")
    hi = (f"सावधान: {family_hi or 'एक ठगी वाला संदेश'} आ रहा है। "
          "इसके लिंक न खोलें, इसके नंबर पर फ़ोन न करें और कभी ओटीपी या यूपीआई पिन न बताएं। "
          "अगर किसी के पैसे गए हैं तो तुरंत 1930 पर फ़ोन करें।")
    return en, hi


def _trick_spans(message: str) -> tuple[list[tuple[int, int]], list[str]]:
    """Where the disguised words are: any word whose folded form differs from its plain
    lowercase form (look-alike letters, digits for letters, dropped vowels, broken-up words)."""
    from .normalize import fold as _fold
    spans, quotes = [], []
    for m in re.finditer(r"\S+", message):
        word = m.group().strip(".,;:!?()[]{}'\"")
        if not word or len(word) < 3 or "://" in word or "@" in word:
            continue
        if _fold(word).text != word.lower() and not re.fullmatch(r"[\d.,:/\-₹]+", word):
            start = message.index(word, m.start())
            spans.append((start, start + len(word)))
            quotes.append(word)
    return spans[:12], quotes[:6]


_FAMILY_TALK = re.compile(r"\b(?:maa|mummy|mumma|mom|mum|papa|dad|didi|bhaiya|bhai|beta|nani|dadi|nana|dada|chachu|mama)\b")


class Checker:
    def __init__(self, model: TextModel | None = None, use_llm: bool = True):
        self.model = model if model is not None else TextModel()
        self.use_llm = use_llm
        self.fusion = _load_fusion()
        self._provenance = None

    def check(self, message: str, sender: str | None = None, use_llm: bool | None = None,
              llm_opinion: llm_mod.LlmOpinion | None = None, explain: bool = True) -> Verdict:
        message = (message or "")[:MAX_CHARS]
        folded = fold(message)
        hits, protective = find_tactics(folded)
        links = find_links(message)
        entities = find_entities(message)
        tricks = evasion_report(message)

        evidence: list[Evidence] = []
        for h in hits:
            evidence.append(Evidence("tactic", h.code, h.name, h.why, h.why_hi, NAMES_HI.get(h.code, ""),
                                     h.weight, h.spans, h.quotes))
        for l in links:
            for f in l.findings:
                evidence.append(Evidence("link", f.code, _link_title(f.code), f.detail,
                                         _LINK_WHY_HI.get(f.code, ""), _LINK_TITLES_HI.get(f.code, "संदिग्ध लिंक"),
                                         f.weight, [(l.start, l.end)], [l.text]))
        if tricks and (hits or any(l.findings for l in links)):
            spans, quotes = _trick_spans(message)
            evidence.append(Evidence(
                "evasion", "evasion", "Hides words from spam filters",
                "It uses " + "; ".join(tricks) + ". Genuine companies have no reason to do this.",
                "इसमें स्पैम फ़िल्टर से शब्द छिपाने की चालें हैं। असली कंपनियों को ऐसा करने की ज़रूरत नहीं होती।",
                "स्पैम फ़िल्टर से शब्द छिपाता है", 0.3, spans, quotes))
        sender_ev = _sender_evidence(sender, folded.text)
        if sender_ev:
            evidence.append(sender_ev)

        codes = {h.code for h in hits}
        if any(l.findings and max(f.weight for f in l.findings) >= 0.5 for l in links):
            codes.add("link")
        rule_risk = _combine([e.weight for e in evidence])
        # Two strong tactics together are worse than either alone.
        if len({e.code for e in evidence if e.weight >= 0.3}) >= 2:
            rule_risk = 1 - (1 - rule_risk) * 0.6
        official = [l for l in links if l.official_for and not l.findings]
        bad_links = any(l.findings for l in links)
        # A safety line ("never share your OTP") or an official link only counts in a
        # message's favour when the message asks for nothing. Otherwise a scam could
        # clear itself by adding "SBI never asks for OTP" at the end.
        unofficial = any(not l.official_for for l in links)
        asks = bool(codes & REQUESTS) or bad_links or unofficial
        # Safety lines and official links only help a message that shows no scam sign of
        # its own. Otherwise a scammer could add "We never ask for your OTP" and slip through.
        weak_only = codes <= {"urgency", "authority_claim"}
        if (protective or official) and not asks and weak_only:
            rule_risk *= 0.6
        if registered_sender(sender) and not (codes & HARD_REQUESTS):
            # Registered sender names can't be used by an ordinary phone, so they lower
            # (never remove) suspicion that rests on wording or a link alone.
            rule_risk *= 0.7
        if official and not bad_links and not any(e.kind in ("phone", "upi") for e in entities):
            # Every link is the organisation's own site and there's no number to call:
            # a scammer gains nothing from sending you to the real bank.
            rule_risk *= 0.5

        # Text model
        tm = self.model.predict(message) if self.model.ready else None
        tm_info = None
        risk = fuse(rule_risk, tm.probability if tm else None, self.fusion)
        # A message that speaks to no one ("my account got blocked, I'll go to the branch")
        # and gives no link, number or UPI ID to act on can't be a confident scam.
        contact = bool(links) or any(e.kind in ("phone", "upi", "email") for e in entities)
        if not contact and _FIRST_PERSON.search(folded.text) and not _ADDRESSED.search(folded.text):
            risk = min(risk, LIKELY - 0.01)
        # Nothing to act on (no link, number, UPI ID or email) and nothing asked except
        # hurry: an ordinary "call me, urgent" between family can't be more than a minor sign.
        if not contact and codes <= {"urgency"}:
            risk = min(risk, CAREFUL - 0.01)
        # A family member asking a parent for money, with no new number, no link and no
        # account to pay into, is ordinary family life; the "new number" scam has its own sign.
        if not contact and codes <= {"urgency", "payment_request"} and _FAMILY_TALK.search(folded.text) \
                and not re.search(r"gift\s*cards?|vouchers?|codes?\b", folded.text):
            risk = min(risk, CAREFUL - 0.01)
        # Only a message that is mostly a safety warning counts as one. A scam with
        # "We never ask for your OTP" tacked onto the end is still a scam.
        coverage = sum(len(p.quote) for p in protective) / max(len(folded.text), 1)
        advisory = any(_ADVISORY.search(p.quote) for p in protective) and coverage >= 0.3
        # A message that is mostly a public warning ("no agency does a digital arrest")
        # names the threat it warns about, so its own tactic hits don't count against it.
        mostly_warning = coverage >= 0.5 and codes <= {"urgency", "authority_claim", "legal_threat"}
        if advisory and not asks and (weak_only or mostly_warning):
            # Reads like a safety warning ("beware of fake messages") and asks for nothing.
            risk = max(rule_risk, risk * 0.5)
        if tm:
            tm_info = {"probability": round(tm.probability, 3), "pushed_by": tm.pushed_by}
            if tm.probability >= 0.8 and rule_risk < 0.3:
                evidence.append(Evidence(
                    "model", "text_model", "Worded like known scams",
                    "Satark's text model, trained on labelled messages, finds this wording close to scam messages, "
                    "though no specific trick above was matched.",
                    "Satark का टेक्स्ट मॉडल इस भाषा को ठगी वाले संदेशों जैसा पाता है, हालाँकि कोई खास चाल नहीं मिली।",
                    "जाने-माने ठगी वाले संदेशों जैसी भाषा", 0.0, source="text model"))

        # Local AI second opinion: can add grounded evidence, never lowers the risk.
        want_llm = self.use_llm if use_llm is None else use_llm
        op = llm_opinion if llm_opinion is not None else (llm_mod.ask(message) if want_llm else llm_mod.LlmOpinion(status="skipped"))
        ai_info = {"status": op.status, "model": op.model, "verdict": op.verdict, "confidence": op.confidence,
                   "explanation": op.explanation, "dropped_quotes": len(op.dropped),
                   "rejected": op.dropped[:5], "seconds": op.seconds}
        if op.status == "ok":
            new_weights = []
            for c in op.claims:
                t = BY_CODE[c.code]
                if c.code in codes:
                    # agreement: mark the existing evidence as confirmed
                    for e in evidence:
                        if e.code == c.code and e.source == "rules":
                            e.source = "rules + local AI"
                    continue
                codes.add(c.code)
                evidence.append(Evidence("ai", c.code, t.name, t.why, t.why_hi, NAMES_HI.get(c.code, ""),
                                         t.weight * 0.6, [c.span], [c.quote], source="local AI"))
                new_weights.append(t.weight * 0.6)
            if op.verdict == "scam" and op.confidence and op.claims:
                # a verdict counts only when the AI backed it with at least one quote we found
                new_weights.append(0.25 * op.confidence)
            risk = 1 - (1 - risk) * (1 - _combine(new_weights))

        level = "scam" if risk >= LIKELY else "careful" if risk >= CAREFUL else "clear"
        family = family_hi = None
        if level != "clear":
            for name, name_hi, rule in FAMILIES:
                if rule(codes):
                    family, family_hi = name, name_hi
                    break
            else:
                family, family_hi = OTHER_FAMILY

        disagreement = None
        dis_hi: list[str] = []
        if tm:
            if rule_risk >= 0.65 and tm.probability < 0.4:
                disagreement = ("The rules found clear scam tricks, but the text model wasn't sure. "
                                "That usually means new wording for an old trick.")
                dis_hi.append("नियमों को ठगी की साफ़ चालें मिलीं, लेकिन टेक्स्ट मॉडल पक्का नहीं था। अक्सर इसका मतलब पुरानी चाल के लिए नए शब्द होते हैं।")
            elif rule_risk < 0.3 and tm.probability >= 0.8:
                disagreement = ("No known trick was matched, but the text model thinks the wording "
                                "looks like a scam. Treat it with care.")
                dis_hi.append("कोई जानी-पहचानी चाल नहीं मिली, लेकिन टेक्स्ट मॉडल को भाषा ठगी जैसी लगती है। सावधानी रखें।")
        if op.status == "ok" and op.verdict == "genuine" and level == "scam":
            disagreement = ((disagreement + " ") if disagreement else "") + (
                "The local AI called it genuine, but Satark doesn't let the AI clear a message "
                "the rules flagged.")
            dis_hi.append("लोकल एआई ने इसे असली बताया, लेकिन Satark नियमों से पकड़े गए संदेश को एआई के कहने पर साफ़ नहीं मानता।")

        actions, actions_hi = _actions(codes, level)
        when = datetime.now(timezone.utc).astimezone().strftime("%d %b %Y, %H:%M")
        warn_en, warn_hi = _family_warning(family, family_hi, codes)
        evidence.sort(key=lambda e: -e.weight)
        return Verdict(
            level=level, label=LEVELS[level][0], label_hi=LEVELS[level][1],
            score=int(risk * 100), family=family, family_hi=family_hi,
            evidence=evidence, protective=[p.quote for p in protective],
            links=[{"text": l.text, "defanged": l.defanged(), "domain": l.registrable,
                    "official_for": l.official_for, "start": l.start, "end": l.end,
                    "findings": [asdict(f) for f in l.findings]} for l in links],
            entities=[{"kind": e.kind, "value": e.value, "masked": e.masked(), "start": e.start, "end": e.end}
                      for e in entities],
            text_model=tm_info, local_ai=ai_info, disagreement=disagreement,
            disagreement_hi=" ".join(dis_hi) or None,
            actions=actions, actions_hi=actions_hi,
            report_text=_report(message, family, evidence, links, entities, sender, when),
            family_warning=warn_en, family_warning_hi=warn_hi, checked_at=when,
            rule_risk=round(rule_risk, 3),
            seen_before=self._seen_before(message) if level != "clear" and explain else [],
            counterfactual=self._without(message, sender, evidence) if level != "clear" and explain else None,
        )

    def _without(self, message: str, sender: str | None, evidence: list[Evidence]) -> dict | None:
        """Re-check the message with every highlighted part blanked out. If the verdict
        drops, the highlights are what the verdict rests on; if it doesn't, the rest of
        the wording carries it too."""
        spans = sorted({sp for e in evidence for sp in e.spans})
        if not spans:
            return None
        chars = list(message)
        for a, b in spans:
            for i in range(max(a, 0), min(b, len(chars))):
                if not chars[i].isspace():
                    chars[i] = " "
        v = self.check("".join(chars), sender=sender, use_llm=False, explain=False)
        return {"score": v.score, "level": v.level, "label": v.label, "label_hi": v.label_hi,
                "removed": len(spans)}

    def _seen_before(self, message: str) -> list[dict]:
        # Display only: computed after the score and never fed back into it.
        try:
            if self._provenance is None:
                from .provenance import Provenance
                self._provenance = Provenance()
            return [asdict(m) for m in self._provenance.find(message)]
        except Exception:
            return []


_LINK_TITLES = {
    "brand_mismatch": "Link uses a brand's name on someone else's website",
    "typosquat": "Link is a misspelling of a real website",
    "homograph_of_official": "Link copies a real website with look-alike letters",
    "idn_homograph": "Link uses look-alike letters",
    "userinfo_trick": "Link hides its real destination",
    "official_decoy": "Link puts an official name in front of a fake site",
    "raw_ip": "Link goes to a bare number address",
    "shortener": "Link is shortened, hiding where it goes",
    "free_hosting": "Link is on free hosting",
    "risky_tld": "Link uses a cheap web address ending",
    "messy_host": "Link looks like a throwaway site",
    "apk_download": "Link downloads an app file",
    "no_https": "Link is not encrypted",
    "hidden_link": "Link is written so filters miss it",
}


_LINK_TITLES_HI = {
    "brand_mismatch": "किसी और की वेबसाइट पर ब्रांड का नाम",
    "typosquat": "असली वेबसाइट के नाम की गलत वर्तनी",
    "homograph_of_official": "मिलते-जुलते अक्षरों से असली साइट की नकल",
    "official_decoy": "असली नाम आगे लगाकर नकली साइट",
    "idn_homograph": "मिलते-जुलते अक्षरों वाला लिंक",
    "userinfo_trick": "लिंक अपनी असली मंज़िल छिपाता है",
    "raw_ip": "लिंक सिर्फ़ नंबरों वाले पते पर जाता है",
    "shortener": "छोटा किया गया लिंक, मंज़िल छिपी है",
    "free_hosting": "मुफ़्त होस्टिंग पर बना पेज",
    "risky_tld": "सस्ते वेब पते वाला लिंक",
    "messy_host": "फेंकने वाली साइट जैसा लिंक",
    "apk_download": "लिंक से ऐप फ़ाइल डाउनलोड होती है",
    "no_https": "लिंक सुरक्षित (https) नहीं है",
    "hidden_link": "फ़िल्टर से छिपाकर लिखा गया लिंक",
}
_LINK_WHY_HI = {
    "brand_mismatch": "लिंक में बैंक या कंपनी का नाम है, लेकिन वेबसाइट उनकी नहीं है।",
    "typosquat": "यह असली वेबसाइट के नाम से एक-दो अक्षर अलग है।",
    "homograph_of_official": "यह असली साइट जैसी दिखती है, लेकिन इसमें दूसरी भाषा के मिलते-जुलते अक्षर हैं।",
    "official_decoy": "पते की शुरुआत असली नाम से है, लेकिन असली साइट कोई और है।",
    "idn_homograph": "पते में अंग्रेज़ी जैसे दिखने वाले दूसरी भाषा के अक्षर हैं।",
    "userinfo_trick": "“@” से पहले का हिस्सा दिखावा है, लिंक उसके बाद वाली साइट पर जाता है।",
    "raw_ip": "लिंक किसी नाम वाली वेबसाइट पर नहीं, सिर्फ़ नंबरों वाले पते पर जाता है।",
    "shortener": "छोटा लिंक छिपाता है कि वह असल में कहाँ जाता है।",
    "free_hosting": "मुफ़्त होस्टिंग पर कोई भी मिनटों में बैंक जैसा पेज बना सकता है।",
    "risky_tld": "यह सस्ता वेब पता है जो भारतीय बैंक या सरकार इस्तेमाल नहीं करते।",
    "messy_host": "पता लंबा है या उसमें बहुत सारे हाइफ़न हैं।",
    "apk_download": "लिंक प्ले स्टोर के बाहर से ऐप फ़ाइल (.apk) डाउनलोड करता है।",
    "no_https": "लिंक एन्क्रिप्टेड नहीं है।",
    "hidden_link": "पता स्पेस या “dot” शब्द के साथ लिखा है ताकि फ़िल्टर उसे लिंक न समझें।",
}


def _link_title(code: str) -> str:
    return _LINK_TITLES.get(code, "Suspicious link")
