"""Command line: python -m satark "message text" [--sender AX-HDFCBK-T] [--json] [--ai]"""

import argparse
import json
import sys

from .engine import Checker


def main() -> int:
    ap = argparse.ArgumentParser(prog="satark", description="Check a message for scam tricks.")
    ap.add_argument("message", nargs="?", help="message text (reads standard input if left out)")
    ap.add_argument("--sender", help="sender name or number, if known")
    ap.add_argument("--json", action="store_true", help="print the full result as JSON")
    ap.add_argument("--ai", action="store_true", help="also ask the local AI (catches more, more false alarms)")
    args = ap.parse_args()
    message = args.message if args.message is not None else sys.stdin.read()
    if not message.strip():
        ap.error("give a message to check")
    v = Checker(use_llm=args.ai).check(message, sender=args.sender)
    if args.json:
        print(json.dumps(v.to_dict(), ensure_ascii=False, indent=2))
        return 0
    print(f"{v.label} (risk {v.score}/100)" + (f": {v.family}" if v.family else ""))
    for e in v.evidence:
        quote = f'  "{e.quotes[0]}"' if e.quotes else ""
        print(f"- {e.title} [{e.source}]{quote}")
    if v.disagreement:
        print(f"Note: {v.disagreement}")
    print("\nWhat to do:")
    for a in v.actions:
        print(f"- {a}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
