"""Seen before: finds published scam messages that read almost the same as the one
being checked, and shows who reported them and when.

This is display only. It never changes the score, so a match can't make a genuine
message look worse, and leaving it out can't make a scam look safer.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from .model import prepare

DATA = Path(__file__).resolve().parent.parent / "data"
SETS = ("realworld", "blind", "blind2")
# Tuned on these same message sets (scripts/eval_provenance.py), so treat it as a
# tuned value, not a tested one. The closest genuine message to any indexed scam is
# 0.51 (an NDMA test alert); reworded copies of one scam campaign sit above 0.55.
THRESHOLD = 0.55


@dataclass
class Match:
    similarity: float
    source_name: str
    source_url: str
    published: str
    kind: str
    text: str


class Provenance:
    def __init__(self, sets: tuple[str, ...] = SETS, threshold: float = THRESHOLD):
        self.threshold = threshold
        self.rows: list[dict] = []
        for name in sets:
            path = DATA / f"{name}.jsonl"
            if not path.exists():
                continue
            for line in path.read_text(encoding="utf-8").splitlines():
                r = json.loads(line)
                if r.get("label") == 1 and r.get("source_url"):
                    self.rows.append(r)
        self.vec = self.matrix = None
        if self.rows:
            from sklearn.feature_extraction.text import TfidfVectorizer
            self.vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
            self.matrix = self.vec.fit_transform([prepare(r["text"]) for r in self.rows])

    def similarities(self, message: str):
        if self.vec is None:
            return []
        q = self.vec.transform([prepare(message)])
        return (self.matrix @ q.T).toarray().ravel()

    def find(self, message: str, limit: int = 2, exclude_text: str | None = None) -> list[Match]:
        sims = self.similarities(message)
        order = sorted(range(len(sims)), key=lambda i: -sims[i])
        out: list[Match] = []
        for i in order:
            if sims[i] < self.threshold or len(out) >= limit:
                break
            r = self.rows[i]
            if exclude_text is not None and r["text"] == exclude_text:
                continue
            out.append(Match(round(float(sims[i]), 3), r.get("source_name", ""), r["source_url"],
                             r.get("published", ""), r.get("kind", ""), r["text"][:160]))
        return out
