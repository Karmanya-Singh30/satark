"""How often "Seen before" matches, and how often it would point a genuine message at a scam.

For each set, the index is built from the OTHER sets only, so a message never finds itself.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from satark.provenance import SETS, THRESHOLD, Provenance  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--threshold", type=float, default=THRESHOLD)
    args = ap.parse_args()
    print(f"threshold {args.threshold}\n")
    print("| Set | Scams with a match | Genuine messages with a match (false matches) | Highest genuine similarity |")
    print("|---|---|---|---|")
    for name in SETS:
        others = tuple(s for s in SETS if s != name)
        idx = Provenance(others, threshold=args.threshold)
        rows = [json.loads(l) for l in open(Path(__file__).resolve().parent.parent / "data" / f"{name}.jsonl")]
        scam = [r for r in rows if r["label"] == 1]
        gen = [r for r in rows if r["label"] == 0]
        hit = sum(1 for r in scam if idx.find(r["text"]))
        gmax = [max(idx.similarities(r["text"]), default=0) for r in gen]
        fm = sum(1 for g in gmax if g >= args.threshold)
        print(f"| {name} | {hit} of {len(scam)} | {fm} of {len(gen)} | {max(gmax):.2f} |")
    # As the app runs: every set in the index. Genuine messages are never in the index,
    # so this is the false-match rate a user would see.
    full = Provenance(SETS, threshold=args.threshold)
    gen_all = []
    for name in SETS:
        gen_all += [json.loads(l) for l in open(Path(__file__).resolve().parent.parent / "data" / f"{name}.jsonl")
                    if json.loads(l)["label"] == 0]
    sims = [max(full.similarities(r["text"]), default=0) for r in gen_all]
    print(f"\nWith the full index the app uses: {sum(s >= args.threshold for s in sims)} of {len(gen_all)} genuine "
          f"messages reach the threshold; the closest is {max(sims):.2f}. The threshold was tuned on these sets.")


if __name__ == "__main__":
    main()
