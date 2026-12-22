"""Train the Satark text model on the hand-written corpus and save it.

Run: python scripts/train.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from sklearn.model_selection import StratifiedKFold, cross_val_predict  # noqa: E402
from sklearn.metrics import f1_score, precision_score, recall_score  # noqa: E402

from sklearn.linear_model import LogisticRegression  # noqa: E402

from satark.engine import FUSION_PATH, Checker  # noqa: E402
from satark.model import build, load_jsonl, prepare, save, train  # noqa: E402


class _NoModel:
    ready = False


def main() -> None:
    texts, labels = load_jsonl(ROOT / "data" / "handwritten.jsonl")
    y = np.array(labels)
    X = [prepare(t) for t in texts]
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=7)
    proba = cross_val_predict(build(), X, y, cv=cv, method="predict_proba")[:, 1]
    pred = (proba >= 0.5).astype(int)
    print(f"training messages: {len(y)} ({y.sum()} scam, {len(y) - y.sum()} genuine)")
    print("5-fold cross-validation on the hand-written corpus (same author, so optimistic):")
    print(f"  precision {precision_score(y, pred):.3f}  recall {recall_score(y, pred):.3f}  f1 {f1_score(y, pred):.3f}")
    # Adversarial augmentation: rewrite each training scam the way the red-team attacker
    # would (synonyms, dropped vowels, filler, fake safety lines, removed urgency words),
    # and pad genuine messages with the same filler and safety lines so those carry no
    # signal. Hinglish rewrites and hidden links are held out, to test whether the
    # defence generalises to tricks it never trained on. Only training messages are used.
    import random

    from satark.redteam import candidates

    rng = random.Random(11)
    trained_families = ["synonym", "vowel_drop", "filler", "fake_safety", "drop_urgency"]
    aug_texts, aug_labels = list(texts), list(labels)
    for t, lab in zip(texts, labels):
        fams = trained_families if lab == 1 else ["filler", "fake_safety", "synonym", "drop_urgency"]
        for _ in range(2):
            cur = t
            for _ in range(rng.randint(1, 3)):
                options = candidates(cur, fams, rng, limit=30)
                if not options:
                    break
                cur = rng.choice(options)[0]
            if cur != t:
                aug_texts.append(cur)
                aug_labels.append(lab)
    print(f"adversarial augmentation: {len(aug_texts) - len(texts)} rewritten training messages added")
    pipe = train(aug_texts, aug_labels)
    save(pipe)
    print("saved satark/assets/text_model.joblib")

    # Learn how much to trust the rules versus the text model. The text model's
    # scores here come from cross-validation, so the fusion never sees a score
    # the model produced on a message it was trained on.
    rules = Checker(model=_NoModel(), use_llm=False)  # type: ignore[arg-type]
    rule_risk = np.array([rules.check(t).rule_risk for t in texts])
    stack = LogisticRegression(class_weight="balanced").fit(np.c_[rule_risk, proba], y)
    params = {"rule_weight": float(stack.coef_[0][0]), "model_weight": float(stack.coef_[0][1]),
              "bias": float(stack.intercept_[0])}
    FUSION_PATH.write_text(json.dumps(params, indent=2) + "\n")
    print(f"saved fusion weights {params}")


if __name__ == "__main__":
    main()
