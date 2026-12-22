"""Find links in a message and check whether they lead where they claim to."""

from __future__ import annotations

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

from .brands import (
    BRAND_TLDS, BRANDS, FREE_HOSTS, GOVERNMENT_SUFFIXES, KNOWN_TLDS, MULTI_LEVEL_SUFFIXES,
    REGULATED_SUFFIXES, RISKY_TLDS, SHORTENERS,
)
from .normalize import HOMOGLYPHS

# hxxp://, [.] and (dot) are how people "defang" links when forwarding them.
_DEFANG = [(re.compile(r"hxxp", re.I), "http"), (re.compile(r"\[\.\]|\(\.\)|\[dot\]|\(dot\)", re.I), ".")]

_TRAILING = ".,;:!?)]}'\""

# Character swaps used in typosquats, beyond plain edit distance.
_CONFUSABLE = [("rn", "m"), ("vv", "w"), ("cl", "d"), ("1", "l"), ("0", "o"), ("3", "e"), ("4", "a"), ("5", "s"), ("l", "i")]


@dataclass
class LinkFinding:
    code: str
    weight: float
    detail: str


@dataclass
class Link:
    text: str
    start: int
    end: int
    host: str
    registrable: str
    official_for: str | None = None
    findings: list[LinkFinding] = field(default_factory=list)

    @property
    def risk(self) -> float:
        r = 0.0
        for f in self.findings:
            r = 1 - (1 - r) * (1 - f.weight)
        return r

    def defanged(self) -> str:
        return self.text.replace("http", "hxxp").replace(".", "[.]")


def _undefang(text: str) -> str:
    for pat, rep in _DEFANG:
        text = pat.sub(rep, text)
    return text


def registrable_domain(host: str) -> str:
    """Return the part of a host name that its owner registered."""
    host = host.strip(".").lower()
    labels = host.split(".")
    if len(labels) <= 2:
        return host
    last_two = ".".join(labels[-2:])
    if last_two in MULTI_LEVEL_SUFFIXES:
        return ".".join(labels[-3:])
    return last_two


def _suffix(registrable: str) -> str:
    return registrable.split(".", 1)[1] if "." in registrable else ""


def _sld(registrable: str) -> str:
    return registrable.split(".", 1)[0]


def _edit_distance(a: str, b: str) -> int:
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1]


def _deconfuse(label: str) -> str:
    out = "".join(HOMOGLYPHS.get(c, c) for c in label)
    for a, b in _CONFUSABLE:
        out = out.replace(a, b)
    return out


OFFICIAL = {d: brand for brand, info in BRANDS.items() for d in info["domains"]}
_KEYWORDS = sorted(
    ((kw, brand) for brand, info in BRANDS.items() for kw in info["keywords"]),
    key=lambda x: -len(x[0]),
)


_SCAMMY_AFFIX = (
    "kyc", "login", "update", "verify", "verification", "bank", "online", "net", "card",
    "reward", "rewards", "rewardz", "points", "secure", "help", "care", "support", "pay",
    "yono", "refund", "redeem", "service", "services", "customer", "alert", "block",
    "india", "in", "app", "apk", "portal", "official", "pan", "link",
)


def _keyword_in(kw: str, tokens: list[str]) -> bool:
    """Is a brand keyword part of the host? Short names need a scammy partner word.
    Look-alike spellings count too: amaz0n, netfIix (capital I), paypa1."""
    kw_d = _deconfuse(kw)
    tokens = tokens + [_deconfuse(t) for t in tokens]
    for t in tokens:
        if len(kw) >= 5 and kw_d in t:
            return True
        if t == kw:
            return True
        if len(kw) >= 5 and kw in t:
            return True
        if t.startswith(kw) and t[len(kw):] in _SCAMMY_AFFIX:
            return True
        if t.endswith(kw) and t[: -len(kw)] in _SCAMMY_AFFIX:
            return True
    return False


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def _decode_idn(host: str) -> str:
    try:
        return host.encode("ascii").decode("idna") if "xn--" in host else host
    except UnicodeError:
        return host


def analyse_host(host: str, path: str = "", scheme: str = "", userinfo: bool = False) -> tuple[str, str | None, list[LinkFinding]]:
    findings: list[LinkFinding] = []
    host = host.lower().rstrip(".")
    shown = _decode_idn(host)
    idn = shown != host or not host.isascii() or "xn--" in host
    if idn:
        ascii_like = "".join(HOMOGLYPHS.get(c, c) for c in shown)
        findings.append(LinkFinding(
            "idn_homograph", 0.55,
            f"The address uses non-English letters that look like English ones (it reads as “{ascii_like}”)."))
        host_for_checks = ascii_like
    else:
        host_for_checks = host

    if userinfo:
        findings.append(LinkFinding(
            "userinfo_trick", 0.6,
            "The part before “@” is decoration; the link really goes to the site after it."))

    if _is_ip(host_for_checks.split(":")[0]):
        return host_for_checks, None, findings + [LinkFinding(
            "raw_ip", 0.5, "The link goes to a bare number address instead of a named website.")]

    reg = registrable_domain(host_for_checks.split(":")[0])
    suffix = _suffix(reg)
    tld = reg.rsplit(".", 1)[-1]

    # Checks that apply even on big trusted domains: anyone can host a page there.
    for free in FREE_HOSTS:
        if host_for_checks == free or host_for_checks.endswith("." + free):
            findings.append(LinkFinding(
                "free_hosting", 0.35,
                f"The page is on free hosting ({free}), where anyone can publish a copy of a bank page in minutes."))
            break
    if path.lower().split("?")[0].endswith(".apk"):
        findings.append(LinkFinding(
            "apk_download", 0.7, "The link downloads an Android app file (.apk) from outside the Play Store."))
    # An official name used as a decoy prefix: sbi.co.in.verify-now.top, india.gov.in.ref.ru
    padded = "." + host_for_checks.split(":")[0] + "."
    for decoy in list(OFFICIAL) + ["gov.in", "nic.in", "bank.in"]:
        if "." + decoy + "." in padded and reg != decoy and not reg.endswith("." + decoy) \
                and not padded.endswith("." + decoy + "."):
            findings.append(LinkFinding(
                "official_decoy", 0.6,
                f"It starts with “{decoy}” to look official, but the site is really {reg}."))
            break

    if reg in OFFICIAL and not any(f.code in ("free_hosting", "apk_download") for f in findings):
        brand = OFFICIAL[reg]
        if idn:
            findings = [f for f in findings if f.code != "idn_homograph"]
            findings.append(LinkFinding(
                "homograph_of_official", 0.85,
                f"It is built to look exactly like {reg}, the site of {brand}, but it is a different address."))
            return reg, None, findings
        return reg, brand, findings
    if tld in BRAND_TLDS and not findings and not idn:
        return reg, BRAND_TLDS[tld], findings
    if suffix in GOVERNMENT_SUFFIXES and not findings:
        return reg, "Government of India", findings
    if suffix in REGULATED_SUFFIXES and not findings:
        return reg, "an RBI-registered bank or finance company", findings
    if reg in OFFICIAL or suffix in GOVERNMENT_SUFFIXES | REGULATED_SUFFIXES:
        return reg, None, findings

    if reg in SHORTENERS:
        findings.append(LinkFinding(
            "shortener", 0.3, "A link shortener hides where the link really goes."))
    # A brand's name used on a domain the brand does not own.
    tokens = [t for t in re.split(r"[.\-_]", host_for_checks) if t]
    for kw, brand in _KEYWORDS:
        if _keyword_in(kw, tokens) and not any(reg == d for d in BRANDS[brand]["domains"]):
            findings.append(LinkFinding(
                "brand_mismatch", 0.6,
                f"It uses the name “{kw}” but {reg} is not a website of {brand}. "
                f"{brand} uses {', '.join(BRANDS[brand]['domains'][:2])}."))
            break
    else:
        # Typosquats: hdfcbnak.com, lcicibank.com, sbl.co.in
        sld = _deconfuse(_sld(reg))
        for official, brand in OFFICIAL.items():
            o_sld = _deconfuse(_sld(official))
            if len(o_sld) < 4:
                continue
            dist = _edit_distance(sld, o_sld)
            if 0 < dist <= (1 if len(o_sld) < 7 else 2) or (sld == o_sld and reg != official):
                findings.append(LinkFinding(
                    "typosquat", 0.6,
                    f"{reg} is one or two letters away from {official}, the real site of {brand}."))
                break

    if tld in RISKY_TLDS:
        findings.append(LinkFinding(
            "risky_tld", 0.2, f"The site ends in “.{tld}”, a cheap ending that Indian banks and government don't use."))
    if host_for_checks.count("-") >= 2 or len(host_for_checks) > 40:
        findings.append(LinkFinding(
            "messy_host", 0.1, "The address is long or full of hyphens, a common sign of a throwaway site."))
    if scheme == "http":
        findings.append(LinkFinding("no_https", 0.05, "The link is not encrypted (http, not https)."))
    return reg, None, findings


# A host written with spaces or "dot" so filters don't see it: "sbi-kyc . xyz", "t . ly/abc".
# Endings that are also everyday words ("in", "co", "me") only count when a path follows
# or the message ends there, so "shipped . in transit" and "5 . in the evening" stay text.
_HIDDEN_TLDS = ("com|in|net|org|xyz|top|site|online|info|shop|live|ly|me|co|cc|app|link|click|icu|buzz|cfd|"
                "sbs|vip")
_WORDLIKE_TLDS = {"in", "co", "me", "info", "shop", "live", "link", "click", "app", "site", "online", "top"}
_HIDDEN = re.compile(
    r"(?i)(?<![\w.])((?:[a-z0-9\-]*[a-z\-][a-z0-9\-]*(?:\s+\.\s*|\s+\(?dot\)?\s+|\s*\[dot\]\s*))+"
    rf"(?:{_HIDDEN_TLDS}))(?![\w-])(/\S*)?")


def hidden_links(message: str) -> list[Link]:
    """Addresses written with spaces or "dot" so that filters don't see a link ("sbi-kyc . xyz")."""
    out = []
    for m in _HIDDEN.finditer(message):
        raw = m.group(1)
        tld = re.split(r"[\s.\]]+", raw.strip())[-1].lower()
        labels = [x for x in re.split(r"\s*\(?dot\)?\s*|\s*\[dot\]\s*|\s*\.\s*", raw.lower()) if x]
        if len(labels) < 2 or (len(labels[0]) < 3 and ".".join(labels) not in SHORTENERS):
            continue
        if tld in _WORDLIKE_TLDS and not m.group(2) and message[m.end():].strip(" .!,") != "":
            continue
        host = re.sub(r"(?i)\s*\(?dot\)?\s*|\s*\.\s*", ".", raw).strip(".").lower()
        if host.count(".") < 1 or len(host) < 4:
            continue
        reg, official, findings = analyse_host(host)
        findings.insert(0, LinkFinding(
            "hidden_link", 0.5,
            f"The address “{host}” is written with spaces or the word “dot” so that link filters miss it."))
        out.append(Link(raw, m.start(1), m.end(1), host, reg, None, findings))
    return out


def find_links(message: str) -> list[Link]:
    """Extract links from the original message, with positions."""
    links: list[Link] = []
    # Undefang in a way that keeps positions: replace in a copy of equal length is not
    # possible, so we search the raw text and undefang each match on its own.
    pattern = re.compile(
        r"(?ix)(?:h(?:tt|xx)ps?://(?:[^\s/@]+@)?|www\.|(?<![@\w.\-]))"
        r"(?:\d{1,3}(?:\.\d{1,3}){3}|(?:[\w\-]+(?:\.|\[\.\]|\(\.\)|\[dot\]))+[a-z\u0080-\uffff]{2,24})(?::\d+)?(?:/[^\s<>\"'`]*)?"
    )
    for m in pattern.finditer(message):
        raw = m.group().rstrip(_TRAILING)
        start, end = m.start(), m.start() + len(raw)
        if message[end:end + 1] == "@":  # "hospital.help@okaxis" is a UPI ID, not a link
            continue
        url = _undefang(raw)
        if not re.match(r"(?i)https?://", url):
            url_for_parse = "http://" + url
            scheme = ""
        else:
            url_for_parse = url
            scheme = url.split(":", 1)[0].lower()
        try:
            parts = urlsplit(url_for_parse)
        except ValueError:
            continue
        host = parts.hostname or ""
        if not host or "." not in host:
            continue
        tld = host.rsplit(".", 1)[-1]
        explicit = bool(re.match(r"(?i)(https?|hxxps?)://|www\.", raw))
        if not explicit and (tld not in KNOWN_TLDS or not tld.isascii()):
            continue  # "e.g", "Rs.500", "a.m" and friends
        if not explicit and re.fullmatch(r"[\d.]+", host):
            continue
        reg, official, findings = analyse_host(
            host, parts.path, scheme, userinfo=bool(parts.username))
        links.append(Link(raw, start, end, host, reg, official, findings))
    taken = [(l.start, l.end) for l in links]
    for h in hidden_links(message):
        if not any(s <= h.start < e or s < h.end <= e for s, e in taken):
            links.append(h)
    return links
