"""A small text model that learns how scam messages are worded.

The rule detectors only catch tactics someone thought to write down. This model
learns word and character patterns from labelled examples, so it can lean
toward "scam" on wording no rule covers. It runs on the folded text, so the
same evasion tricks that fool keyword filters do not fool it.

It is deliberately small (TF-IDF features and logistic regression): it trains
in a second on a laptop, needs no GPU or download, and every prediction can be
explained by the words that pushed it.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

import joblib
import sklearn
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

from .normalize import fold

_STOP = set("""a an the and or to of in on at for is are was were be been this that it its your you
we our us i me my he she they them his her from by with as will has have had do does not no can
dear hi hello please kindly sir madam ji hai ka ki ke ko se me""".split())

DEFAULT_PATH = Path(__file__).resolve().parent / "assets" / "text_model.joblib"
TRAINING_DATA = Path(__file__).resolve().parent.parent / "data" / "handwritten.jsonl"


_URLISH = re.compile(r"(?i)\b(?:https?://|hxxps?://|www\.)\S+|\b[\w\-]+(?:\.[\w\-]+)*\.(?:com|in|net|org|xyz|top|site|online|info|shop|live|co|me|ly|gl|io|app|cc|cfd|click|link|sbi)\b\S*")
_UPI_ID = re.compile(r"\b[\w.\-]{2,}@[a-z]{2,}\b")
_PHONE_NO = re.compile(r"(?<!\d)(?:\+?91[\s\-]?)?[6-9][\dx]{4}[\s\-]?[\dx]{5}(?![\dx])")
_NUMBER = re.compile(r"\d[\d,.]*")


def prepare(text: str) -> str:
    """Folded text with links, UPI IDs, phone numbers and other numbers replaced by
    placeholders, so the model learns wording and can't memorise specific numbers."""
    t = fold(text).text
    # Drop safety boilerplate ("we never ask for your OTP") so that adding it can't
    # make a scam look genuine to the model.
    from .tactics import _PROTECTIVE
    t = _PROTECTIVE.sub(" ", t)
    t = _URLISH.sub(" urltoken ", t)
    t = _UPI_ID.sub(" upitoken ", t)
    t = _PHONE_NO.sub(" phonetoken ", t)
    t = _NUMBER.sub(" numtoken ", t)
    return t


def build() -> Pipeline:
    features = FeatureUnion([
        ("words", TfidfVectorizer(
            analyzer="word", ngram_range=(1, 2), min_df=1, sublinear_tf=True,
            token_pattern=r"(?u)\b\w[\w']+\b")),
        ("chars", TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), min_df=2, sublinear_tf=True, max_features=20000)),
    ])
    try:  # scikit-learn 1.10+ names the regularisation strength alpha (= 1/C)
        clf = LogisticRegression(alpha=0.25, class_weight="balanced", max_iter=2000)
    except TypeError:
        clf = LogisticRegression(C=4.0, class_weight="balanced", max_iter=2000)
    return Pipeline([("features", features), ("clf", clf)])


def load_jsonl(path: Path) -> tuple[list[str], list[int]]:
    texts, labels = [], []
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                row = json.loads(line)
                texts.append(row["text"])
                labels.append(int(row["label"]))
    return texts, labels


def train(texts: list[str], labels: list[int]) -> Pipeline:
    pipe = build()
    pipe.fit([prepare(t) for t in texts], labels)
    return pipe


@dataclass
class TextModelResult:
    probability: float  # chance the wording is a scam's, 0 to 1
    pushed_by: list[str]  # words that pushed toward "scam"


class TextModel:
    def __init__(self, path: Path = DEFAULT_PATH):
        self.path = Path(path)
        self.pipe: Pipeline | None = None
        try:
            saved = joblib.load(self.path) if self.path.exists() else None
            if isinstance(saved, dict) and saved.get("sklearn") == sklearn.__version__:
                self.pipe = saved["pipe"]
                self.pipe.predict_proba(["test"])
        except Exception:  # saved with another scikit-learn version
            self.pipe = None
        if self.pipe is None and TRAINING_DATA.exists():
            # Retrain from the bundled corpus; takes about a second.
            texts, labels = load_jsonl(TRAINING_DATA)
            self.pipe = train(texts, labels)

    @property
    def ready(self) -> bool:
        return self.pipe is not None

    def predict(self, text: str) -> TextModelResult | None:
        if not self.pipe:
            return None
        folded = prepare(text)
        prob = float(self.pipe.predict_proba([folded])[0][1])
        return TextModelResult(prob, self._top_words(folded))

    def _top_words(self, folded: str, k: int = 5) -> list[str]:
        words: TfidfVectorizer = self.pipe.named_steps["features"].transformer_list[0][1]
        n_words = len(words.vocabulary_)
        coef = self.pipe.named_steps["clf"].coef_[0][:n_words]
        vec = words.transform([folded])
        idx = vec.nonzero()[1]
        contrib = [(coef[i] * vec[0, i], i) for i in idx]
        contrib = [c for c in contrib if c[0] > 0]
        contrib.sort(reverse=True)
        names = words.get_feature_names_out()
        out = []
        for _, i in contrib:
            name = names[i]
            if all(w in _STOP or w.endswith("token") or not w.isalpha() or len(w) < 3 for w in name.split()):
                continue
            out.append(name)
            if len(out) == k:
                break
        return out


def save(pipe: Pipeline, path: Path = DEFAULT_PATH) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump({"sklearn": sklearn.__version__, "pipe": pipe}, path)


def predict_many(pipe: Pipeline, texts: list[str]) -> np.ndarray:
    return pipe.predict_proba([prepare(t) for t in texts])[:, 1]
