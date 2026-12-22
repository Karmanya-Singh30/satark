"""Does Satark give the same answer when a message arrives as a screenshot?

Renders each message of a test set as a chat-bubble image, reads it back with the
offline OCR, and compares character error rate and verdicts with the typed text.
Messages in Devanagari are skipped, because the OCR model reads Latin script only.

Run: python scripts/eval_screenshots.py --data data/blind2.jsonl
"""
import argparse
import io
import json
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from PIL import Image, ImageDraw, ImageFont  # noqa: E402

from satark import ocr  # noqa: E402
from satark.engine import CAREFUL, Checker  # noqa: E402


def render(text: str) -> bytes:
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 28)
    except OSError:
        font = ImageFont.load_default(size=28)
    lines = [l for para in text.split("\n") for l in (textwrap.wrap(para, 42) or [""])]
    img = Image.new("RGB", (760, 80 + 38 * len(lines)), "#0b141a")
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([16, 16, 744, 50 + 38 * len(lines)], radius=14, fill="#202c33")
    for i, line in enumerate(lines):
        d.text((36, 34 + 38 * i), line, font=font, fill="#e9edef")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def cer(a: str, b: str) -> float:
    a, b = " ".join(a.split()), " ".join(b.split())
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1] / max(1, len(a))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "blind2.jsonl"))
    args = ap.parse_args()
    rows = [json.loads(l) for l in open(args.data, encoding="utf-8") if l.strip()]
    rows = [r for r in rows if not any("\u0900" <= c <= "\u097f" for c in r["text"])]
    c = Checker(use_llm=False)
    errs, same, text_hits, img_hits, scams = [], 0, 0, 0, 0
    for r in rows:
        read = ocr.read_text(render(r["text"]))
        errs.append(cer(r["text"], read))
        a = c.check(r["text"]).score / 100 >= CAREFUL
        b = c.check(read).score / 100 >= CAREFUL
        same += a == b
        if r["label"] == 1:
            scams += 1
            text_hits += a
            img_hits += b
    errs.sort()
    print(f"{len(rows)} messages rendered as screenshots (Latin script only)")
    print(f"median character error rate: {errs[len(errs) // 2]:.1%}; worst: {errs[-1]:.1%}")
    print(f"same verdict from screenshot as from text: {same} of {len(rows)}")
    print(f"scams flagged from text: {text_hits} of {scams}; from screenshot: {img_hits} of {scams}")


if __name__ == "__main__":
    main()
