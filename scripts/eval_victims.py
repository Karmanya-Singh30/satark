"""Satark on real scam messages quoted word for word by police, bank and fact-check alerts.

data/victims.jsonl was collected on 22 Dec 2026, after the other sets, and is never used
for training or tuning. It holds scams only, so it measures how many scams are caught,
not false alarms.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from satark.engine import Checker  # noqa: E402
from satark.provenance import THRESHOLD, Provenance  # noqa: E402

TEMPLATE = 0.85  # at or above this, the same message template already appears in an earlier set


def main() -> None:
    c, p = Checker(use_llm=False), Provenance()
    rows = [json.loads(l) for l in (ROOT / "data" / "victims.jsonl").read_text(encoding="utf-8").splitlines()]
    print("# Real scam messages from police, bank and fact-check alerts\n")
    print("Collected 22 Dec 2026, after the other sets, and never used for training or tuning. Each text is quoted "
          "word for word by its source; some sources left out the link or number (see notes in data/victims.jsonl). "
          "Scams only, so this measures catches, not false alarms.\n")
    print("| Satark said | Score | Closest earlier message | Scam type | Source |\n|---|---|---|---|---|")
    groups = {"all": [0, 0], "not the same template": [0, 0], "unlike anything earlier": [0, 0]}
    for r in rows:
        v = c.check(r["text"], explain=False)
        s = max(p.similarities(r["text"]))
        hit = v.level != "clear"
        for g, ok in (("all", True), ("not the same template", s < TEMPLATE), ("unlike anything earlier", s < THRESHOLD)):
            if ok:
                groups[g][0] += hit
                groups[g][1] += 1
        print(f"| {v.label} | {v.score} | {s:.2f} | {r['kind']} | [{r['source_name']}]({r['source_url']}) |")
    print()
    for g, (k, n) in groups.items():
        print(f"- Flagged ({g}): {k} of {n}")
    print(f"\n\"Not the same template\" is below {TEMPLATE} similarity to every message in the earlier sets; "
          f"\"unlike anything earlier\" is below {THRESHOLD}, the cut-off the app uses for \"Reported before\".")


if __name__ == "__main__":
    main()
