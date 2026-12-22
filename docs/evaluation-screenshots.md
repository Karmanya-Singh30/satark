# Screenshots: reading a message from a picture

`scripts/eval_screenshots.py` draws each test message as a chat bubble (Latin script only), reads it back offline with RapidOCR, and checks the text Satark reads. These are clean, generated screenshots; real phone screenshots with other fonts, dark mode or cropping may read worse.

| Set | Same verdict as the typed text | Median character error rate | Scams flagged: typed / screenshot |
|---|---:|---:|---:|
| Blind set 2 (46 messages) | 43 of 46 | 0.7% | 22 of 25 / 20 of 25 |
| Real alerts (17 scams) | 17 of 17 | 1.0% | 17 of 17 / 17 of 17 |

Reading from a screenshot loses some scams (2 of 25 on blind set 2, none of 17 on the real alerts), mostly where a misread letter breaks a key word or a link. Hindi screenshots are not tested: the bubble renderer only draws Latin script.

The bubbles are drawn in DejaVu Sans, so the script needs that font to reproduce these figures. With Pillow's built-in fallback font (what Windows uses without DejaVu), blind set 2 drops to 14 of 25 scams caught from screenshots: results depend on the font.
