"""Red-team Satark: how many small rewrites does it take to make a caught scam look clean?

Run: python scripts/redteam.py --data data/blind2.jsonl [--max-edits 5] [--families ...]
Only scams that Satark catches before the attack are attacked.
"""
import argparse
import json
import statistics
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from satark.engine import CAREFUL, Checker  # noqa: E402
from satark.redteam import FAMILIES, attack  # noqa: E402


def run(path: str, max_edits: int, families: list[str], beam: int) -> dict:
    rows = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    c = Checker(use_llm=False)
    targets = [r["text"] for r in rows if r["label"] == 1 and c.check(r["text"]).score / 100 >= CAREFUL]
    results = [attack(t, c, max_edits=max_edits, beam=beam, families=families, seed=i) for i, t in enumerate(targets)]
    fooled = [a for a in results if a.fooled]
    by_k = {k: sum(1 for a in fooled if a.edits <= k) for k in range(1, max_edits + 1)}
    return {"targets": len(targets), "fooled": len(fooled), "by_k": by_k,
            "median_edits": statistics.median([a.edits for a in fooled]) if fooled else None,
            "examples": [(a.original, a.steps[-1].text, [s.edit for s in a.steps[1:]]) for a in fooled[:5]]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "blind2.jsonl"))
    ap.add_argument("--max-edits", type=int, default=5)
    ap.add_argument("--beam", type=int, default=4)
    ap.add_argument("--families", nargs="*", default=FAMILIES)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    t0 = time.time()
    r = run(args.data, args.max_edits, args.families, args.beam)
    if args.json:
        print(json.dumps(r, ensure_ascii=False))
        return
    print(f"{Path(args.data).name}: attacked {r['targets']} scams Satark caught, edit types: {', '.join(args.families)}")
    for k, n in r["by_k"].items():
        print(f"  fooled within {k} edit{'s' if k > 1 else ''}: {n} of {r['targets']} ({n / max(1, r['targets']):.0%})")
    print(f"  median edits when fooled: {r['median_edits']}   ({time.time() - t0:.0f}s)")
    for orig, final, edits in r["examples"]:
        print("\n  BEFORE:", orig[:160].replace("\n", " "))
        print("  AFTER: ", final[:160].replace("\n", " "))
        print("  EDITS: ", "; ".join(edits))


if __name__ == "__main__":
    main()
