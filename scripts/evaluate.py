"""Measure Satark on the real-world message set and on disguised scams.

Run: python scripts/evaluate.py [--out docs/evaluation.md]

Two experiments:
1. Real-world set (data/realworld.jsonl): messages quoted verbatim in news,
   government and bank pages. Never used for training.
2. Robustness: every real scam is rewritten five ways that scammers use to slip
   past filters, and checked with Satark's clean-up step on and off.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from satark import normalize  # noqa: E402
from satark.engine import CAREFUL, LIKELY, Checker  # noqa: E402
from satark.model import TextModel  # noqa: E402

CYRILLIC = {"a": "а", "e": "е", "o": "о", "p": "р", "c": "с", "x": "х", "y": "у", "i": "і"}
LEET = {"o": "0", "i": "1", "e": "3", "a": "4", "s": "5"}
KEY_WORDS = ["account", "blocked", "block", "kyc", "otp", "pin", "electricity", "disconnected",
             "update", "suspended", "lottery", "won", "refund", "parcel", "address", "verify", "pan",
             "click", "link", "reward", "points", "job", "task", "tonight", "today", "immediately"]


def _on_key_words(text: str, fn) -> str:
    out = text
    for w in KEY_WORDS:
        idx = 0
        low = out.lower()
        while True:
            j = low.find(w, idx)
            if j < 0:
                break
            new = fn(out[j:j + len(w)])
            out = out[:j] + new + out[j + len(w):]
            low = out.lower()
            idx = j + len(new)
    return out


def homoglyphs(text: str) -> str:
    return _on_key_words(text, lambda w: "".join(CYRILLIC.get(c, c) if c.islower() else c for c in w))


def zero_width(text: str) -> str:
    return _on_key_words(text, lambda w: "\u200b".join(w))


def leetspeak(text: str) -> str:
    return _on_key_words(text, lambda w: "".join(LEET.get(c.lower(), c) if k % 2 else c for k, c in enumerate(w)))


def spaced(text: str) -> str:
    return _on_key_words(text, lambda w: " ".join(w))


def combined(text: str) -> str:
    rnd = random.Random(len(text))
    fns = [homoglyphs, zero_width, leetspeak]
    return _on_key_words(text, lambda w: rnd.choice([
        lambda x: "".join(CYRILLIC.get(c, c) for c in x),
        lambda x: "\u200b".join(x),
        lambda x: "".join(LEET.get(c, c) for c in x),
    ])(w))


SMALL_CAPS = dict(zip("abcdefghijklmnopqrstuvwxyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡʏᴢ"))


def emoji_inside(text: str) -> str:
    return _on_key_words(text, lambda w: w[:2] + "🔒" + w[2:] if len(w) > 3 else w)


def small_caps(text: str) -> str:
    return _on_key_words(text, lambda w: "".join(SMALL_CAPS.get(c, c) for c in w))


def accents(text: str) -> str:
    return _on_key_words(text, lambda w: "".join(c + "\u0301" if k % 2 == 0 and c.isalpha() else c for k, c in enumerate(w)))


TRANSFORMS = [("Original text", lambda t: t), ("Look-alike letters", homoglyphs), ("Invisible characters", zero_width),
              ("Digits for letters", leetspeak), ("Spaced-out letters", spaced), ("All tricks mixed", combined),
              ("Emoji inside words*", emoji_inside), ("Small capital letters*", small_caps),
              ("Accent marks on letters*", accents)]


def load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.open(encoding="utf-8") if l.strip()]


def metrics(y: list[int], flagged: list[bool]) -> dict:
    tp = sum(1 for a, b in zip(y, flagged) if a == 1 and b)
    fp = sum(1 for a, b in zip(y, flagged) if a == 0 and b)
    fn = sum(1 for a, b in zip(y, flagged) if a == 1 and not b)
    tn = sum(1 for a, b in zip(y, flagged) if a == 0 and not b)
    p = tp / (tp + fp) if tp + fp else 0.0
    r = tp / (tp + fn) if tp + fn else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "precision": p, "recall": r, "f1": f}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "realworld.jsonl"))
    ap.add_argument("--out", default=None)
    ap.add_argument("--llm", action="store_true", help="also run the local AI through Ollama (slow)")
    args = ap.parse_args()

    rows = load(Path(args.data))
    y = [r["label"] for r in rows]
    model = TextModel()
    full = Checker(model=model, use_llm=False)

    class NoModel:
        ready = False

    rules_only = Checker(model=NoModel(), use_llm=False)  # type: ignore[arg-type]

    lines: list[str] = []
    w = lines.append
    w("# Satark evaluation\n")
    w(f"Real-world set: {len(rows)} messages ({sum(y)} scam, {len(y) - sum(y)} genuine), "
      "each quoted verbatim on a public news, government, bank or fact-check page. "
      f"None of them is used for training. Sources are listed in `data/{Path(args.data).name}`.\n")

    full_scores = [full.check(r["text"]).score / 100 for r in rows]
    rule_scores = [rules_only.check(r["text"]).score / 100 for r in rows]  # neutral model term
    model_probs = [model.predict(r["text"]).probability for r in rows]

    w("## 1. Real-world messages\n")
    w("A message counts as flagged when Satark says **Be careful** or **Likely scam**.\n")
    w("| Detector | Precision | Recall | F1 | Scams missed | Genuine flagged |")
    w("|---|---:|---:|---:|---:|---:|")
    for name, scores, th in [("Rules only", rule_scores, CAREFUL), ("Text model only", model_probs, 0.5),
                             ("Satark (rules + text model)", full_scores, CAREFUL)]:
        m = metrics(y, [s >= th for s in scores])
        w(f"| {name} | {m['precision']:.2f} | {m['recall']:.2f} | {m['f1']:.2f} | {m['fn']} of {sum(y)} | {m['fp']} of {len(y) - sum(y)} |")
    m = metrics(y, [s >= LIKELY for s in full_scores])
    w(f"\nAt the stricter **Likely scam** level alone: precision {m['precision']:.2f}, recall {m['recall']:.2f}, "
      f"{m['fp']} genuine messages flagged.\n")

    misses = [(r, s) for r, s in zip(rows, full_scores) if r["label"] == 1 and s < CAREFUL]
    false_alarms = [(r, s) for r, s in zip(rows, full_scores) if r["label"] == 0 and s >= CAREFUL]
    if misses:
        w("Scams Satark missed:\n")
        for r, s in misses:
            w(f"- ({r['kind']}, score {round(s * 100)}) {r['text'][:140]}")
        w("")
    if false_alarms:
        w("Genuine messages Satark flagged:\n")
        for r, s in false_alarms:
            w(f"- ({r['kind']}, score {round(s * 100)}) {r['text'][:140]}")
        w("")

    w("## 2. Disguised scams\n")
    scams = [r["text"] for r in rows if r["label"] == 1]
    w(f"Each of the {len(scams)} real scams is rewritten with a trick scammers use to slip past keyword filters, "
      "applied to the words that give the scam away. Detection rate = share flagged **Be careful** or higher.\n")
    w("| Disguise | Clean-up step off | Clean-up step on |")
    w("|---|---:|---:|")
    for name, fn in TRANSFORMS:
        variants = [fn(t) for t in scams]
        normalize.ENABLED = False
        off = sum(full.check(v).score / 100 >= CAREFUL for v in variants) / len(variants)
        normalize.ENABLED = True
        on = sum(full.check(v).score / 100 >= CAREFUL for v in variants) / len(variants)
        w(f"| {name} | {off:.0%} | {on:.0%} |")
    w("\nWith the clean-up step off, the rules and the text model both read the raw text, as a plain keyword "
      "filter would. The text model was trained once, on cleaned text, and is the same in both columns. "
      "The first five disguises use the same letter tables as the clean-up step, so they show the step works "
      "rather than that it generalises. Rows marked * were added after a reviewer beat the first version with them.\n")

    if args.llm:
        from satark import llm
        w("## 3. With the local AI\n")
        w(f"Model: `{llm.MODEL}` through Ollama, temperature 0.\n")
        ops = [llm.ask(r["text"]) for r in rows]
        ok = [o for o in ops if o.status == "ok"]
        w(f"The AI answered {len(ok)} of {len(rows)} messages.\n")
        if not ok:
            print("\n".join(lines))
            print("\nThe local AI is not running (start Ollama), so section 3 was skipped.")
            return
        ai_only = [o.status == "ok" and o.verdict in ("scam", "suspicious") for o in ops]
        with_ai = [full.check(r["text"], llm_opinion=o).score / 100 >= CAREFUL for r, o in zip(rows, ops)]
        w("| Detector | Precision | Recall | Scams missed | Genuine flagged |")
        w("|---|---:|---:|---:|---:|")
        for name, flags in [("Local AI alone (zero-shot)", ai_only),
                            ("Satark without AI", [s >= CAREFUL for s in full_scores]),
                            ("Satark with AI", with_ai)]:
            m = metrics(y, flags)
            w(f"| {name} | {m['precision']:.2f} | {m['recall']:.2f} | {m['fn']} of {sum(y)} | {m['fp']} of {len(y) - sum(y)} |")
        kept = sum(len(o.claims) for o in ok)
        dropped = sum(len(o.dropped) for o in ok)
        w(f"\nThe AI quoted {kept + dropped} pieces of evidence; {dropped} failed the check (not in the message, "
          "too short to prove anything, or an unknown tactic) and were thrown away.")
        secs = sorted(o.seconds for o in ok)
        w(f"Median time per answer: {secs[len(secs) // 2]:.1f} s.\n")
        ai_scores = [full.check(r["text"], llm_opinion=o).score / 100 for r, o in zip(rows, ops)]
        pairs = list(zip(rows, full_scores, ai_scores))
        for title, hit in [
            ("Genuine messages the AI pushed into a warning", lambda l, a, b: l == 0 and a < CAREFUL <= b),
            ("Scams the AI newly caught", lambda l, a, b: l == 1 and a < CAREFUL <= b),
            ("Genuine messages the AI pushed up to Likely scam", lambda l, a, b: l == 0 and a < LIKELY <= b),
        ]:
            found = [r for r, a, b in pairs if hit(r["label"], a, b)]
            w(f"{title}: {len(found)}")
            for r in found:
                w(f"- ({r['kind']}) {r['text'][:140]}")
        for name, scores in [("without AI", full_scores), ("with AI", ai_scores)]:
            labels = [r["label"] for r, s in zip(rows, scores) if s >= LIKELY]
            w(f"\"Likely scam\" {name}: right {sum(labels)} of {len(labels)} times.")

    report = "\n".join(lines)
    print(report)
    if args.out:
        Path(args.out).write_text(report + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
