"""Read the text out of a screenshot, offline.

Uses RapidOCR (PaddleOCR models in ONNX format, shipped inside the pip package),
so nothing is downloaded at run time. It reads English letters and digits well.
It does not read Devanagari, so Hindi screenshots should be pasted as text.
"""

from __future__ import annotations

import io
import re
from functools import lru_cache

_TIME = re.compile(r"^\s*\d{1,2}[:.]\d{2}\s*(?:am|pm)?\s*[✓✔]*\s*$", re.I)


@lru_cache(maxsize=1)
def _engine():
    from rapidocr_onnxruntime import RapidOCR  # imported lazily: optional dependency
    # Low-memory settings: the defaults peak near 500 MB and crashed a 512 MB host.
    # One thread: extra threads thrash a fractional-CPU host (125 s vs 25 s per screenshot).
    # det_limit_side_len: the default 736 enlarges a phone screenshot before finding text; 480 is
    # about 30% faster and read more accurately on the rendered test sets.
    # det_unclip_ratio: the default 1.6 crops words so tightly that small text loses its spaces
    # ("Yourelectricitywill"), which hid scams.
    return RapidOCR(max_side_len=1280, det_limit_side_len=480, rec_batch_num=1, use_cls=False,
                    intra_op_num_threads=1, det_unclip_ratio=2.0)


def available() -> bool:
    try:
        import rapidocr_onnxruntime  # noqa: F401
        return True
    except ImportError:
        return False


def read_text(image_bytes: bytes) -> str:
    """Return the text in the image, top to bottom, with wrapped lines joined."""
    from PIL import Image

    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    if max(img.size) > 2200:  # phone screenshots are large; this keeps OCR under a second or two
        img.thumbnail((2200, 2200))
    # Small pictures lose spaces and words unless enlarged first. With a longer side of about
    # 1000 px or more, enlarging reads worse, so those are left alone.
    elif max(img.size) < 900:
        img = img.resize((img.width * 2, img.height * 2), Image.LANCZOS)
    import numpy as np

    result, _ = _engine()(np.array(img)[:, :, ::-1])  # RGB to BGR, as the OCR engine expects
    if not result:
        return ""
    # Group boxes into lines by vertical overlap, then read each line left to right.
    items = []
    for box, text, _score in result:
        ys = [p[1] for p in box]
        items.append((min(ys), max(ys), min(p[0] for p in box), text.strip()))
    items.sort(key=lambda b: (b[0] + b[1]) / 2)
    rows: list[list[tuple]] = []
    for it in items:
        mid = (it[0] + it[1]) / 2
        if rows:
            top = sum(b[0] for b in rows[-1]) / len(rows[-1])
            bottom = sum(b[1] for b in rows[-1]) / len(rows[-1])
            if top <= mid <= bottom:
                rows[-1].append(it)
                continue
        rows.append([it])
    lines = []
    for row in rows:
        line = " ".join(b[3] for b in sorted(row, key=lambda b: b[2]) if b[3])
        if line and not _TIME.match(line):
            lines.append(line)
    return " ".join(lines)
