"""Are the highlights what the verdict rests on, and do the scores mean what they say?

1. Deletion test: blank out the highlighted parts of each flagged scam and re-check.
   Compared against blanking the same number of characters chosen at random.
2. Calibration: how often a message at each warning level really is a scam, with
   95% Wilson intervals, plus expected calibration error (ECE) and Brier score.
"""
import argparse
import json
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from satark.engine import Checker  # noqa: E402


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def pct(k, n):
    lo, hi = wilson(k, n)
    return f"{k} of {n} ({100 * k / n:.0f}%, 95% CI {100 * lo:.0f} to {100 * hi:.0f}%)" if n else "none"


def blank(text: str, spans) -> str:
    chars = list(text)
    for a, b in spans:
        for i in range(max(a, 0), min(b, len(chars))):
            if not chars[i].isspace():
                chars[i] = " "
    return "".join(chars)


def random_spans(text: str, spans, rng: random.Random):
    """Random whole words outside the highlights, up to (not over) the highlights' length."""
    need = sum(b - a for a, b in spans)
    covered = set()
    for a, b in spans:
        covered.update(range(a, b))
    words = [(m.start(), m.end()) for m in __import__("re").finditer(r"\S+", text)
             if not covered.intersection(range(m.start(), m.end()))]
    rng.shuffle(words)
    out, got = [], 0
    for a, b in words:
        if got + (b - a) > need:
            continue
        out.append((a, b))
        got += b - a
    return out


def _ece(probs, ys, bins: int = 5) -> float:
    e = 0.0
    for b in range(bins):
        idx = [i for i, p in enumerate(probs) if b / bins <= p < (b + 1) / bins or (b == bins - 1 and p == 1.0)]
        if idx:
            e += len(idx) / len(probs) * abs(sum(probs[i] for i in idx) / len(idx) - sum(ys[i] for i in idx) / len(idx))
    return e


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sets", default="realworld,blind,blind2")
    args = ap.parse_args()
    c = Checker(use_llm=False)
    rng = random.Random(0)
    rows = []
    for name in args.sets.split(","):
        for line in (ROOT / "data" / f"{name}.jsonl").read_text(encoding="utf-8").splitlines():
            r = json.loads(line)
            r["set"] = name
            rows.append(r)

    print("## Deletion test\n")
    flagged = drop_h = drop_r = 0
    score_h = score_r = 0.0
    tm_h = tm_r = 0.0
    for r in rows:
        if r["label"] != 1:
            continue
        v = c.check(r["text"], explain=False)
        if v.level == "clear":
            continue
        spans = sorted({sp for e in v.evidence for sp in e.spans})
        if not spans:
            continue
        flagged += 1
        p0 = c.model.predict(r["text"]).probability
        hidden = blank(r["text"], spans)
        vh = c.check(hidden, explain=False)
        drop_h += vh.level == "clear"
        score_h += v.score - vh.score
        tm_h += p0 - c.model.predict(hidden).probability
        rand_clear, rand_drop, rand_tm = 0, 0.0, 0.0
        for _ in range(5):
            other = blank(r["text"], random_spans(r["text"], spans, rng))
            vr = c.check(other, explain=False)
            rand_clear += vr.level == "clear"
            rand_drop += v.score - vr.score
            rand_tm += p0 - c.model.predict(other).probability
        drop_r += rand_clear / 5
        score_r += rand_drop / 5
        tm_r += rand_tm / 5
    print(f"Flagged scams with highlights: {flagged}")
    print(f"- Highlights blanked: falls to 'No scam signs found' in {drop_h} of {flagged} ({100 * drop_h / flagged:.0f}%); score drops by {score_h / flagged:.0f} points on average")
    print(f"- Up to the same amount of other, random words blanked: {drop_r:.1f} of {flagged} ({100 * drop_r / flagged:.0f}%); score drops by {score_r / flagged:.0f} points on average")
    print(f"- Text model alone (the rules are built from the highlights, so only this part is a real test): "
          f"blanking the highlights lowers its scam probability by {100 * tm_h / flagged:.0f} points, "
          f"blanking random other words by {100 * tm_r / flagged:.0f}\n")

    for label, subset in (("Development set", [r for r in rows if r["set"] == "realworld"]),
                          ("Blind sets 1 and 2 together", [r for r in rows if r["set"] != "realworld"])):
        if not subset:
            continue
        print(f"## Calibration: {label} ({len(subset)} messages)\n")
        probs, ys, by_level = [], [], {"scam": [0, 0], "careful": [0, 0], "clear": [0, 0]}
        for r in subset:
            v = c.check(r["text"], explain=False)
            probs.append(v.score / 100)
            ys.append(r["label"])
            by_level[v.level][0] += r["label"]
            by_level[v.level][1] += 1
        print("| Satark said | Really scams |\n|---|---|")
        for lvl, name in (("scam", "Likely scam"), ("careful", "Be careful"), ("clear", "No scam signs found")):
            k, n = by_level[lvl]
            print(f"| {name} | {pct(k, n)} |")
        bins = 5
        ece = 0.0
        for b in range(bins):
            idx = [i for i, p in enumerate(probs) if b / bins <= p < (b + 1) / bins or (b == bins - 1 and p == 1.0)]
            if idx:
                conf = sum(probs[i] for i in idx) / len(idx)
                acc = sum(ys[i] for i in idx) / len(idx)
                ece += len(idx) / len(probs) * abs(conf - acc)
        brier = sum((p - y) ** 2 for p, y in zip(probs, ys)) / len(probs)
        boot = sorted(_ece([probs[i] for i in idx], [ys[i] for i in idx])
                      for idx in ([rng.randrange(len(probs)) for _ in probs] for _ in range(1000)))
        print(f"\nExpected calibration error (5 bins): {ece:.3f} (bootstrap 95% interval {boot[25]:.3f} to {boot[974]:.3f}). "
              f"Brier score: {brier:.3f}. About {100 * sum(ys) / len(ys):.0f}% of these messages are scams; "
              f"with fewer scams in a real inbox, each warning level would be right less often.\n")


if __name__ == "__main__":
    main()
