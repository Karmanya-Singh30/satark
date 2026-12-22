import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image, ImageDraw, ImageFont

from satark import ocr, server

pytestmark = pytest.mark.skipif(not ocr.available(), reason="rapidocr-onnxruntime not installed")


def _screenshot(text: str) -> bytes:
    import textwrap
    try:
        font = ImageFont.truetype("DejaVuSans.ttf", 30)
    except OSError:
        font = ImageFont.load_default(size=30)
    lines = textwrap.wrap(text, 40)
    img = Image.new("RGB", (720, 60 + 40 * len(lines)), "#0b141a")
    d = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        d.text((30, 30 + 40 * i), line, font=font, fill="#e9edef")
    buf = io.BytesIO()
    img.save(buf, "PNG")
    return buf.getvalue()


def test_screenshot_is_read_and_checked():
    server.checker.use_llm = False
    client = TestClient(server.app)
    png = _screenshot("Dear Consumer, your electricity power will be disconnected tonight at 9.30 pm "
                      "because your previous month bill was not updated. Contact officer 9812345605.")
    r = client.post("/api/check-image", files={"image": ("s.png", png, "image/png")})
    assert r.status_code == 200, r.text
    d = r.json()
    assert d["from_image"] and "disconnected" in d["message"].lower()
    assert d["family"] == "Fake electricity or gas bill"


def test_blank_image_is_refused_politely():
    client = TestClient(server.app)
    buf = io.BytesIO()
    Image.new("RGB", (200, 200), "white").save(buf, "PNG")
    r = client.post("/api/check-image", files={"image": ("b.png", buf.getvalue(), "image/png")})
    assert r.status_code == 422 and "No text" in r.json()["detail"]


def test_small_text_keeps_its_spaces():
    img = Image.new("RGB", (720, 300), "white")
    ImageDraw.Draw(img).text((20, 60), "Your electricity will be cut tonight.\nCall 9123400005 immediately.",
                             fill="black", font=ImageFont.load_default(size=28))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    assert "electricity will be cut tonight" in ocr.read_text(buf.getvalue())


def test_small_screenshot_scam_is_not_read_as_clear():
    img = Image.new("RGB", (720, 300), "white")
    ImageDraw.Draw(img).multiline_text(
        (36, 40), "Dear consumer your electricity will be cut tonight at 9.30 pm. Call our\n"
        "officer immediately on 9123400005.", fill="black", font=ImageFont.load_default(size=16))
    buf = io.BytesIO()
    img.save(buf, "PNG")
    text = ocr.read_text(buf.getvalue())
    assert "immediately on" in text
    assert server.checker.check(text).level == "scam"
